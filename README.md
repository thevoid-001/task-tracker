# Task Tracker

A multi-service task tracking app used as a DevOps learning project: containerized with Docker, orchestrated with Docker Compose, and (next) deployed on Kubernetes.

## Architecture

```
Browser ──► Frontend (Nginx :8080) ──/api──► Backend (Flask :5000) ──► PostgreSQL (tasks)
                                                      └──────────────► Redis (30s task cache)
```

| Service  | Tech                          | Role                                   |
|----------|-------------------------------|----------------------------------------|
| frontend | Nginx (unprivileged) + HTML/JS | Serves the UI, proxies `/api` to backend |
| backend  | Python 3.12, Flask, Gunicorn   | REST API                               |
| db       | PostgreSQL 16                  | Persistent storage                     |
| redis    | Redis 7                        | Caches the task list                   |

In Compose, the frontend and backend share `frontend-net`; the backend, database, and Redis share `backend-net`. The frontend cannot reach the database directly, and only the frontend publishes a port to the host.

## Project Structure

```
task-tracker/
├── backend/
│   ├── app.py               # Flask API
│   ├── requirements.txt     # Python dependencies
│   ├── Dockerfile           # Multi-stage, non-root image
│   └── .dockerignore
├── frontend/
│   ├── index.html           # Single-page UI
│   ├── nginx.conf           # Static files + /api proxy
│   ├── Dockerfile           # nginx-unprivileged image
│   └── .dockerignore
├── k8s/                     # Kubernetes manifests (coming soon)
├── docker-compose.yml       # Runs all 4 services
├── .env.example             # Template for environment variables
└── README.md
```

## Prerequisites

- Docker and Docker Compose v2
- Git
- `kubectl` and a local cluster (minikube or kind) for the Kubernetes phase

## Quick Start (Docker Compose)

```bash
git clone https://github.com/<your-username>/task-tracker.git
cd task-tracker

cp .env.example .env        # then edit .env and set a real password
docker compose up -d --build
docker compose ps           # wait until all services are "healthy"
```

Open http://localhost:8080.

Useful commands:

```bash
docker compose logs -f backend    # follow backend logs
docker compose down               # stop and remove containers (data is kept)
docker compose down -v            # also delete the database volume
```

## Local Development (without Compose)

Run only the dependencies in Docker and the backend directly:

```bash
docker run -d --name dev-pg -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=tasks -p 5432:5432 postgres:16-alpine
docker run -d --name dev-redis -p 6379:6379 redis:7-alpine

cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py               # http://localhost:5000
```

Clean up with `docker rm -f dev-pg dev-redis`.

> The frontend relies on Nginx to proxy `/api` to the backend, so use the Compose setup to run the full UI.

## API

| Method | Endpoint             | Description                                  |
|--------|----------------------|----------------------------------------------|
| GET    | `/api/tasks`         | List all tasks (reports `cache` or `database` as source) |
| POST   | `/api/tasks`         | Create a task (`{"title": "..."}`)           |
| DELETE | `/api/tasks/<id>`    | Delete a task                                |
| GET    | `/api/health`        | Liveness check (process is up)               |
| GET    | `/api/ready`         | Readiness check (database and Redis reachable) |

## Configuration

The backend is configured entirely through environment variables:

| Variable        | Default     | Description            |
|-----------------|-------------|------------------------|
| `DB_HOST`       | `localhost` | PostgreSQL host        |
| `DB_PORT`       | `5432`      | PostgreSQL port        |
| `DB_NAME`       | `tasks`     | Database name          |
| `DB_USER`       | `postgres`  | Database user          |
| `DB_PASSWORD`   | `postgres`  | Database password      |
| `REDIS_HOST`    | `localhost` | Redis host             |
| `REDIS_PORT`    | `6379`      | Redis port             |

For Compose, set `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` in `.env` (see `.env.example`).

## Container Images

```bash
docker build -t task-backend:0.1.0 ./Backend
docker build -t task-frontend:0.1.0 ./Frontend
```

Both images run as a non-root user and use pinned base image versions.

## Kubernetes Deployment

The `k8s/` directory is empty for now. Planned manifests:

- `namespace.yaml`
- `configmap.yaml` and `secret.yaml`
- `postgres-statefulset.yaml` (with PersistentVolumeClaim) and `postgres-service.yaml`
- `redis-deployment.yaml` and `redis-service.yaml`
- `backend-deployment.yaml` and `backend-service.yaml` (with probes and resource limits)
- `frontend-deployment.yaml` and `frontend-service.yaml`
- `ingress.yaml`

Once added, deploy with:

```bash
kubectl apply -f k8s/
```

## Roadmap

- [x] Backend and frontend application code
- [x] Dockerfiles (multi-stage, non-root)
- [x] Docker Compose with health checks, networks, and a persistent volume
- [ ] Push images to a registry
- [ ] Kubernetes manifests
- [ ] Ingress
- [ ] CI pipeline (GitHub Actions) to build and push images
- [ ] Helm or Kustomize packaging
- [ ] Monitoring (Prometheus + Grafana)