
#!/usr/bin/env bash

set -Eeuo pipefail

# ==============================================================================
# Configuration
# ==============================================================================

APP_NAME="djangospice"
COMPOSE_FILE="compose.yaml"

# ==============================================================================
# Helpers
# ==============================================================================

log() {
    echo
    echo "[$APP_NAME] $1"
}

fail() {
    echo
    echo "[ERROR] $1" >&2
    exit 1
}

# ==============================================================================
# Validate environment
# ==============================================================================

command -v docker >/dev/null 2>&1 \
    || fail "Docker is not installed."

docker compose version >/dev/null 2>&1 \
    || fail "Docker Compose plugin is not installed."

[[ -f "$COMPOSE_FILE" ]] \
    || fail "$COMPOSE_FILE was not found."

[[ -f ".env" ]] \
    || fail ".env was not found. Run: cp .env-example .env"

# ==============================================================================
# Validate Compose configuration
# ==============================================================================

log "Validating Docker Compose configuration..."

docker compose -f "$COMPOSE_FILE" config -q \
    || fail "Invalid Docker Compose configuration."

# ==============================================================================
# Build application image
# ==============================================================================

log "Building application image..."

docker compose -f "$COMPOSE_FILE" build

# ==============================================================================
# Start infrastructure
# ==============================================================================

log "Starting PostgreSQL and Redis..."

docker compose -f "$COMPOSE_FILE" up -d pg redis

# ==============================================================================
# Wait for infrastructure
# ==============================================================================

log "Waiting for PostgreSQL and Redis..."

wait_for_service() {
    local service="$1"
    local max_attempts=30
    local attempt=1

    while [[ "$attempt" -le "$max_attempts" ]]; do
        local status

        status=$(
            docker inspect \
                --format='{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' \
                "$(docker compose -f "$COMPOSE_FILE" ps -q "$service")" \
                2>/dev/null || true
        )

        if [[ "$status" == "healthy" ]]; then
            log "$service is healthy."
            return 0
        fi

        log "Waiting for $service ($attempt/$max_attempts)..."

        sleep 5
        ((attempt += 1))
    done

    fail "$service did not become healthy."
}

wait_for_service pg
wait_for_service redis

# ==============================================================================
# Run migrations and collect static files
# ==============================================================================

log "Running database migrations and collecting static files..."

docker compose -f "$COMPOSE_FILE" run --rm migrate

# ==============================================================================
# Start application services
# ==============================================================================

log "Starting Djangospice services..."

docker compose -f "$COMPOSE_FILE" up -d

# ==============================================================================
# Deployment status
# ==============================================================================

log "Deployment completed."

docker compose -f "$COMPOSE_FILE" ps

echo
echo "Application URL: http://localhost"
echo
echo "Useful commands:"
echo "  docker compose logs -f app"
echo "  docker compose logs -f queue"
echo "  docker compose logs -f schedule"
echo "  docker compose logs -f scheduler"
echo "  docker compose logs -f nginx"
echo "  docker compose down"
echo
