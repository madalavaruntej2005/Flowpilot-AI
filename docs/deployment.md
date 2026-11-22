# FlowPilot AI - Deployment & Infrastructure Guide

FlowPilot AI can be deployed locally, on cloud virtual machines (EC2, GCP Compute Engine, DigitalOcean), or in containerized Kubernetes clusters.

---

## 1. Local Development (Docker Compose)

The easiest way to run the entire stack (PostgreSQL, Redis, Django API, Celery worker, React Frontend) is using `docker-compose.yml`:

```bash
# 1. Clone repository & copy environment variables
cp .env.example .env

# 2. Start all services in the background
docker compose up -d --build

# 3. Apply database migrations
docker compose exec api python manage.py migrate

# 4. Seed initial agents and mock organization
docker compose exec api python manage.py seed_demo_data

# 5. Access the application:
# Frontend:  http://localhost:5173
# API Docs:  http://localhost:8000/api/docs/
# Admin:     http://localhost:8000/admin/
```

---

## 2. Production Deployment Architecture

```mermaid
graph LR
    User[Client Browser] --> Nginx[Nginx Reverse Proxy / SSL]
    Nginx -->|/| Frontend[Vite Production Static Assets]
    Nginx -->|/api/| Gunicorn[Gunicorn / Uvicorn ASGI Application]
    Nginx -->|/ws/| Gunicorn
    Gunicorn --> Postgres[(PostgreSQL Database)]
    Gunicorn --> Redis[(Redis Broker)]
    Redis --> Celery[Celery Async Workers]
    Celery --> External[External APIs: Gmail, Calendar, HubSpot, Slack]
```

---

## 3. Production Deployment Checklist

- [ ] `DEBUG=False` in environment configuration.
- [ ] Strong random strings for `DJANGO_SECRET_KEY` and `ENCRYPTION_KEY`.
- [ ] PostgreSQL with SSL connection and automated daily snapshot backups.
- [ ] Redis configured with persistence (AOF or RDB) and memory limit policy.
- [ ] SSL certificate (Let's Encrypt / Certbot) terminated at Nginx.
- [ ] CORS headers restricted strictly to verified frontend domain.
- [ ] OAuth redirect URIs registered in Google Cloud, HubSpot, and Slack consoles.
- [ ] Celery worker and beat configured via systemd or Docker restart policies.
- [ ] OpenTelemetry and Prometheus exporters hooked into monitoring dashboards.
