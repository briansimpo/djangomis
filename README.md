# djangomis

A Django application powered by [Djangospice](https://github.com/djangospice/djangospice).

## Requirements

- Python 3.12+
- Node.js and npm
- PostgreSQL (or another supported database)
- Redis (for background jobs and realtime features)

## Getting Started

### 1. Clone the project

```bash
git clone <repository-url>
cd djangomis
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows**

```bash
.venv\Scripts\activate
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

### 3. Install Python dependencies

For development:

```bash
pip install -r requirements/development.txt
```

For production:

```bash
pip install -r requirements/production.txt
```

### 4. Install frontend dependencies

```bash
npm install
```

### 5. Configure environment variables

Copy `.env-example` to `.env` if it does not already exist.

Configure the required environment variables, including:

- Django secret key
- Database connection
- Redis connection
- Allowed hosts
- Django settings module

For local development, use:

```env
DJANGO_SETTINGS_MODULE=config.local
```

### 6. Run database migrations

```bash
python manage.py migrate
```

### 7. Build frontend assets

For development:

```bash
npm run dev
```

For production:

```bash
npm run build
```

### 8. Start the development server

```bash
python manage.py runserver
```

Open:

http://localhost:8000

## Project Structure

```text
djangomis/
├── apps/
│   ├── users/
│   └── home/
├── assets/
├── bin/
│   ├── stubs/
│   ├── service/app.sh
│   ├── service/queue.sh
│   ├── service/schedule.sh
│   ├── service/scheduler.sh
│   ├── manage.sh
│   └── deploy.sh
├── bootstrap/
├── config/
├── core/
├── errors/
├── media/
├── requirements/
│   └── presets/
├── static/
├── templates/
├── .env
├── .env-example
├── manage.py
├── server.py
├── package.json
└── vite.config.js
```

### Important directories and files

| Path | Purpose |
|---|---|
| `apps/` | Project applications |
| `assets/` | Frontend source assets |
| `bin/` | Deployment and production service scripts |
| `bin/stubs/` | Supervisor configuration templates |
| `bootstrap/` | Application bootstrap configuration |
| `config/` | Django project settings and configuration |
| `core/` | Project-level core utilities |
| `errors/` | Error pages and handling |
| `media/` | User-uploaded files |
| `requirements/` | Python dependency profiles |
| `static/` | Collected static files |
| `templates/` | Django templates |
| `manage.py` | Django management entry point |
| `server.py` | Production deployment and service management entry point |

## Configuration

Djangospice projects use separate Django settings modules.

| Module | Purpose |
|---|---|
| `config.base` | Shared project settings |
| `config.local` | Local development |
| `config.production` | Production deployment |
| `config.test` | Automated testing |

The active settings module is controlled through `DJANGO_SETTINGS_MODULE` in `.env`.

For example:

```env
DJANGO_SETTINGS_MODULE=config.local
```

Production:

```env
DJANGO_SETTINGS_MODULE=config.production
```

## Applications

Project applications live inside the `apps/` directory.

Applications using `djangospice.package.AppConfig` are discovered automatically by Djangospice.

You do not need to register these applications manually in `config/apps.py`.

## Dependencies

Python dependencies are organized into profiles.

| File | Purpose |
|---|---|
| `requirements/presets/base.txt` | Shared dependencies |
| `requirements/presets/minimal.txt` | Minimal project dependencies |
| `requirements/presets/standard.txt` | Standard project dependencies |
| `requirements/production.txt` | Production dependencies |
| `requirements/development.txt` | Development dependencies |
| `requirements/thirdparty.txt` | Developer-managed third-party dependencies |

Add additional project-specific third-party dependencies to:

```text
requirements/thirdparty.txt
```

## Background Jobs and Scheduling

Djangospice uses Celery and Redis for background job processing and scheduled job execution.

The background processing architecture separates ordinary queued jobs from scheduled jobs.

### Queue

The `queue` service processes background jobs dispatched to the queue.

Start the queue worker during development:

```bash
djangospice queue:work
```

### Scheduler

The `scheduler` service runs Celery Beat and publishes scheduled jobs when their configured execution times are reached.

Start it during development:

```bash
djangospice scheduler:work
```

### Schedule

The `schedule` service executes scheduled jobs that have already been published by the scheduler.

Start it during development:

```bash
djangospice schedule:work
```

### Publishing schedules

To publish scheduled jobs manually:

```bash
djangospice schedule:publish
```

### Service responsibilities

| Service | Responsibility |
|---|---|
| `queue` | Executes ordinary background jobs |
| `scheduler` | Publishes due schedules using Celery Beat |
| `schedule` | Executes published scheduled jobs |

Ensure Redis is running and correctly configured before starting background workers or scheduling services.

## Testing

Run Django's test suite:

```bash
python manage.py test
```

If pytest is installed:

```bash
pytest
```

## Production Deployment

Djangospice projects include `server.py`, a unified entry point for production deployment and service management.

It delegates operations to scripts inside `bin/`. Production deployment and service management do not require a globally installed Djangospice CLI.

### 1. Prepare the production server

Clone the project:

```bash
git clone <repository-url>
cd djangomis
```

The deployment scripts are designed for supported Linux servers, particularly Debian and Ubuntu.

The server should have access to:

- Python 3.12+
- Node.js and npm
- PostgreSQL or another supported database
- Redis
- Git

### 2. Configure production environment

The deployment process creates `.env` from `.env-example` if it does not already exist.

Before starting the application, configure the production environment variables.

At minimum, configure:

```env
DJANGO_SETTINGS_MODULE=config.production
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=your-production-secret
```

Also configure:

- Production database credentials.
- Redis connection settings.
- Allowed hosts.
- Any required external service credentials.

Protect the production `.env` file and never commit production secrets to source control.

### 3. Deploy the application

Run:

```bash
sudo python3 server.py deploy
```

The deployment process, implemented in `bin/deploy.sh`, handles the configured server and application preparation tasks, including:

- Installing required system packages.
- Creating the application service account.
- Creating the project virtual environment if necessary.
- Installing production Python dependencies.
- Preparing application directories and permissions.
- Generating Supervisor configurations.
- Configuring and updating Supervisor.
- Running Django database migrations.
- Collecting static files.

Ensure the production environment is correctly configured before deployment.

### 4. Build frontend assets

Build production frontend assets:

```bash
npm install
npm run build
```

If frontend asset compilation is included in `bin/deploy.sh`, this step is handled by deployment.

### 5. Manage production services

Use `server.py` to manage the application's Supervisor services.

Start all services:

```bash
sudo python3 server.py start
```

Stop all services:

```bash
sudo python3 server.py stop
```

Restart all services:

```bash
sudo python3 server.py restart
```

Check service status:

```bash
sudo python3 server.py status
```

Reload Supervisor configuration:

```bash
sudo python3 server.py reload
```

Individual services can also be managed.

```bash
sudo python3 server.py start app
sudo python3 server.py start queue
sudo python3 server.py start schedule
sudo python3 server.py start scheduler
```

Restart an individual service:

```bash
sudo python3 server.py restart queue
```

### Production services

| Service | Responsibility |
|---|---|
| `app` | Runs the web application |
| `queue` | Processes background jobs |
| `scheduler` | Publishes due schedules using Celery Beat |
| `schedule` | Executes published scheduled jobs |

### 6. Deploy application updates

After pulling application changes:

```bash
git pull
sudo python3 server.py deploy
```

The deployment script repeats its configured deployment operations.

Review `bin/deploy.sh` to understand which operations are performed on every deployment.

### Deployment scripts

| File | Responsibility |
|---|---|
| `server.py` | Unified production management entry point |
| `bin/deploy.sh` | Server preparation and application deployment |
| `bin/manage.sh` | Supervisor service management |
| `bin/service/app.sh` | Web application service configuration |
| `bin/service/queue.sh` | Background queue service configuration |
| `bin/service/scheduler.sh` | Celery Beat scheduler service configuration |
| `bin/service/schedule.sh` | Scheduled job execution service configuration |

**Important:** Production deployment uses Supervisor to manage application processes. The deployment scripts should be reviewed and configured for the target server environment before execution.

## License

Specify the project's license here.