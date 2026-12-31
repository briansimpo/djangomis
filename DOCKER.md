
# Djangospice Docker Deployment

Production-oriented Docker deployment for Djangospice.

## 1. Architecture

The deployment uses Docker Compose to run:

| Service | Responsibility |
|---|---|
| nginx | Reverse proxy and static/media delivery |
| app | Djangospice application server |
| queue | Background queue worker |
| schedule | Schedule worker |
| scheduler | Schedule beat process |
| pg | PostgreSQL database |
| redis | Cache and queue backend |
| migrate | Database migrations and static collection |

The application processes run independently.

## 2. Requirements

Install:

- Docker Engine
- Docker Compose v2
- Git (if deploying from a repository)

Verify:

```bash
docker --version
docker compose version
```

## 3. Project structure

Expected project structure:

```text
project/
├── config/
├── apps/
├── requirements/
│   └── production.txt
├── manage.py
├── Dockerfile
├── compose.yaml
├── docker-deploy.sh
├── .dockerignore
├── .env
├── .env-example
└── docker/
    ├── entrypoint.sh
    └── nginx.conf
```

## 4. Environment configuration

Create your environment file:

```bash
cp .env-example .env
```

Configure at least:

```dotenv
DJANGO_SETTINGS_MODULE=config.settings.production
DJANGO_SECRET_KEY=your-secure-secret
DJANGO_DEBUG=False

DJANGO_HOST=0.0.0.0
DJANGO_PORT=8000

DJANGO_ALLOWED_HOSTS=example.com,www.example.com

DATABASE_HOST=pg
DATABASE_PORT=5432
DATABASE_NAME=djangospice
DATABASE_USER=djangospice
DATABASE_PASSWORD=your-secure-password

REDIS_URL=redis://redis:6379/0
```

Do not commit `.env` to source control.

## 5. Deploy

Make the deployment script executable:

```bash
chmod +x docker-deploy.sh
```

Run:

```bash
./docker-deploy.sh
```

Alternatively, deploy manually:

```bash
docker compose build

docker compose up -d pg redis

docker compose run --rm migrate

docker compose up -d
```

## 6. Verify services

Check running containers:

```bash
docker compose ps
```

Check application logs:

```bash
docker compose logs -f app
```

Check background workers:

```bash
docker compose logs -f queue
docker compose logs -f schedule
docker compose logs -f scheduler
```

Check Nginx:

```bash
docker compose logs -f nginx
```

## 7. Updating the application

Pull the latest source code:

```bash
git pull
```

Rebuild and redeploy:

```bash
docker compose build

docker compose up -d pg redis

docker compose run --rm migrate

docker compose up -d
```

## 8. Restart services

Restart everything:

```bash
docker compose restart
```

Restart only the application:

```bash
docker compose restart app
```

Restart the queue worker:

```bash
docker compose restart queue
```

## 9. Database access

Open a PostgreSQL shell:

```bash
docker compose exec pg sh
```

Then:

```bash
psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"
```

Alternatively:

```bash
docker compose exec pg \
  sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
```

## 10. Database backup

Create a database backup:

```bash
mkdir -p backups

docker compose exec -T pg \
  sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' \
  > backups/djangospice.sql
```

Restore:

```bash
cat backups/djangospice.sql | \
docker compose exec -T pg \
  sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
```

Test backups and restores before relying on them.

## 11. Persistent storage

Docker volumes:

| Volume | Contents |
|---|---|
| pg_data | PostgreSQL database |
| redis_data | Redis persistence |
| static_data | Collected Django static files |
| media_data | User-uploaded files |

List volumes:

```bash
docker volume ls
```

Never remove production volumes during routine deployment.

## 12. Stop the deployment

Stop containers:

```bash
docker compose down
```

This preserves persistent volumes.

Do not use:

```bash
docker compose down -v
```

in production unless you intentionally want to delete persistent data.

## 13. Production security

Before exposing the application publicly:

- Use HTTPS.
- Configure secure Django cookies.
- Set `DJANGO_DEBUG=False`.
- Configure trusted CSRF origins.
- Use strong database and Django secrets.
- Restrict database and Redis access to the internal Docker network.
- Configure email delivery.
- Set up database and media backups.
- Keep Docker images and operating-system packages updated.
- Configure log rotation and monitoring.

## 14. Scheduler deployment

Run one scheduler/beat instance unless the Djangospice scheduler supports distributed locking or leader election.

The queue and schedule workers can be scaled independently when their backends and workloads support it.

Example:

```bash
docker compose up -d --scale queue=3
```

Do not scale the scheduler blindly.

## 15. Troubleshooting

### Application cannot connect to PostgreSQL

Check:

```bash
docker compose ps pg
docker compose logs pg
```

Confirm:

```dotenv
DATABASE_HOST=pg
DATABASE_PORT=5432
```

### Redis connection failure

Check:

```bash
docker compose logs redis
```

Confirm:

```dotenv
REDIS_URL=redis://redis:6379/0
```

### Static files missing

Run:

```bash
docker compose run --rm migrate
```

Check that Django's `STATIC_ROOT` is:

```python
STATIC_ROOT = BASE_DIR / "staticfiles"
```

### Application container exits

Inspect:

```bash
docker compose logs app
```

Verify that the Djangospice CLI is installed and that:

```bash
djangospice app:serve
```

works inside the image.

---

**Djangospice Docker Deployment**
