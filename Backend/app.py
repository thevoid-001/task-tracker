import json
import os
import time

import psycopg2
import redis
from flask import Flask, jsonify, request

app = Flask(__name__)

# All config comes from environment variables (12-factor style).
# This is what lets us configure the same image in Compose and K8s.
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "tasks"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "postgres"),
}

cache = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", "6379")),
    decode_responses=True,
)


def db(query, params=None, fetch=False):
    """Open a connection, run one query, close the connection."""
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cur:
            cur.execute(query, params)
            rows = cur.fetchall() if fetch else None
        conn.commit()
        return rows
    finally:
        conn.close()


def init_db():
    # The DB container may still be starting, so retry a few times.
    for _ in range(15):
        try:
            db(
                """CREATE TABLE IF NOT EXISTS tasks (
                       id SERIAL PRIMARY KEY,
                       title TEXT NOT NULL,
                       done BOOLEAN NOT NULL DEFAULT FALSE
                   )"""
            )
            return
        except psycopg2.OperationalError:
            print("Database not ready, retrying...", flush=True)
            time.sleep(2)
    raise RuntimeError("Could not connect to the database")


init_db()


@app.get("/api/health")
def health():
    # Liveness: "is the process alive?" (no dependency checks)
    return jsonify(status="ok")


@app.get("/api/ready")
def ready():
    # Readiness: "can I actually serve traffic?" (checks dependencies)
    try:
        db("SELECT 1")
        cache.ping()
        return jsonify(status="ready")
    except Exception as e:
        return jsonify(status="not ready", error=str(e)), 503


@app.get("/api/tasks")
def list_tasks():
    cached = cache.get("tasks")
    if cached:
        return jsonify(source="cache", tasks=json.loads(cached))

    rows = db("SELECT id, title, done FROM tasks ORDER BY id", fetch=True)
    tasks = [{"id": r[0], "title": r[1], "done": r[2]} for r in rows]
    cache.set("tasks", json.dumps(tasks), ex=30)
    return jsonify(source="database", tasks=tasks)


@app.post("/api/tasks")
def create_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify(error="title is required"), 400

    rows = db(
        "INSERT INTO tasks (title) VALUES (%s) RETURNING id, title, done",
        (title,),
        fetch=True,
    )
    cache.delete("tasks")  # invalidate cache
    r = rows[0]
    return jsonify(id=r[0], title=r[1], done=r[2]), 201


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    db("DELETE FROM tasks WHERE id = %s", (task_id,))
    cache.delete("tasks")
    return "", 204

@app.get("/")
def index():
    return jsonify(message="Task tracker API", docs="try /api/tasks")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
