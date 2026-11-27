
#!/usr/bin/env bash

set -o errexit
set -o pipefail
set -o nounset

# --------------------------------------------------
# Load shared helper library
# --------------------------------------------------

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

source "$SCRIPT_DIR/../libs/helper.sh"

# --------------------------------------------------
# Project initialization
# --------------------------------------------------

cd "$APP_DIR"

# Activate Python virtual environment
activate_venv

# --------------------------------------------------
# Environment configuration
# --------------------------------------------------

export PYTHONPATH="$APP_DIR${PYTHONPATH:+:$PYTHONPATH}"
export DJANGO_SETTINGS_MODULE="config.settings.production"

# --------------------------------------------------
# Gunicorn configuration
# --------------------------------------------------

GUNICORN_BIND="${GUNICORN_BIND:-127.0.0.1:8000}"

GUNICORN_WORKERS="${GUNICORN_WORKERS:-4}"

GUNICORN_TIMEOUT="${GUNICORN_TIMEOUT:-300}"

GUNICORN_GRACEFUL_TIMEOUT="${GUNICORN_GRACEFUL_TIMEOUT:-30}"

GUNICORN_KEEPALIVE="${GUNICORN_KEEPALIVE:-5}"

GUNICORN_LOG_LEVEL="${GUNICORN_LOG_LEVEL:-info}"

# --------------------------------------------------
# Validate dependencies
# --------------------------------------------------

if ! command -v gunicorn >/dev/null 2>&1; then
    echo "ERROR: Gunicorn is not installed."
    exit 1
fi

if ! python -c "import uvicorn_worker" >/dev/null 2>&1; then
    echo "ERROR: uvicorn-worker is not installed."
    exit 1
fi

# --------------------------------------------------
# Start Django ASGI application
# --------------------------------------------------

echo "Starting Django ASGI application..."
echo "Project: $APP_DIR"
echo "Bind: $GUNICORN_BIND"
echo "Workers: $GUNICORN_WORKERS"
echo "Worker class: UvicornWorker"

exec gunicorn config.asgi:application \
    --chdir "$APP_DIR" \
    --bind "$GUNICORN_BIND" \
    --worker-class uvicorn_worker.UvicornWorker \
    --workers "$GUNICORN_WORKERS" \
    --timeout "$GUNICORN_TIMEOUT" \
    --graceful-timeout "$GUNICORN_GRACEFUL_TIMEOUT" \
    --keep-alive "$GUNICORN_KEEPALIVE" \
    --log-level "$GUNICORN_LOG_LEVEL" \
    --access-logfile - \
    --error-logfile -
