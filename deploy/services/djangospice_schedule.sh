#!/usr/bin/env bash

set -o errexit
set -o pipefail
set -o nounset

# Load shared helper library
source "$(dirname "$0")/../libs/helper.sh"

# Move to project root
cd "$APP_DIR"

# Ensure virtual environment is active
activate_venv

# Set environment variables
export PYTHONPATH="$APP_DIR"
export DJANGO_SETTINGS_MODULE="config.production"

# Start Celery Workers
echo "Starting Djangospice Schedule..."

exec celery -A bootstrap.celery worker -Q djangospice_schedule --concurrency=4 --loglevel=info
