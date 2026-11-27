# Task Tracker

A simple task tracking app with a Python backend API and a static frontend served by Nginx. Designed to run locally for development and to be deployed on Kubernetes.

## Project Structure

```
task-tracker/
├── backend/
│   ├── app.py              # API server
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── index.html          # Single-page UI
│   └── nginx.conf          # Nginx config (static files + API proxy)
├── k8s/                    # Kubernetes manifests (coming soon)
└── README.md
```

## Prerequisites

- Python 3.10+
- Nginx (or Docker) for serving the frontend
- `kubectl` and a cluster (e.g. minikube, kind) for the Kubernetes deployment

## Getting Started

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

The API starts on `http://localhost:5000` by default (adjust if `app.py` uses a different port).

### Frontend

For quick local development, serve the static files with any web server:

```bash
cd frontend
python -m http.server 8080
```

Then open `http://localhost:8080`.

To run with the provided Nginx config instead:

```bash
nginx -c "$(pwd)/frontend/nginx.conf"
```

`nginx.conf` serves `index.html` and proxies API requests to the backend.

## API

| Method | Endpoint          | Description        |
|--------|-------------------|--------------------|
| GET    | `/api/tasks`      | List all tasks     |
| POST   | `/api/tasks`      | Create a task      |
| PUT    | `/api/tasks/<id>` | Update a task      |
| DELETE | `/api/tasks/<id>` | Delete a task      |

> Update this table to match the routes defined in `backend/app.py`.

## Configuration

| Variable | Default | Description              |
|----------|---------|--------------------------|
| `PORT`   | `5000`  | Port the backend listens on |

## Kubernetes Deployment

The `k8s/` directory is empty for now. Planned manifests:

- `backend-deployment.yaml` and `backend-service.yaml`
- `frontend-deployment.yaml` and `frontend-service.yaml`
- `ingress.yaml`
- `configmap.yaml` (Nginx config)

Once added, deploy with:

```bash
kubectl apply -f k8s/
```

## Roadmap

- [ ] Dockerfiles for backend and frontend
- [ ] Kubernetes manifests
- [ ] Persistent storage for tasks
- [ ] Tests and CI


