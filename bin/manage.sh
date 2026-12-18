
#!/usr/bin/env bash

set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

source "$SCRIPT_DIR/../core/helper.sh"

APP_NAME="$(basename "$APP_DIR")"

SERVICES=(
    app
    queue
    schedule
    scheduler
)

ACTION="${1:-status}"
SERVICE="${2:-all}"

# ============================================================
# Validation
# ============================================================

case "$ACTION" in
    start|stop|restart|status)
        ;;
    reload)
        if [[ "$#" -gt 1 ]]; then
            echo "ERROR: reload does not accept a service argument." >&2
            exit 1
        fi
        ;;
    help|--help|-h)
        echo "Usage: $0 {start|stop|restart|status|reload} [service|all]"
        exit 0
        ;;
    *)
        echo "ERROR: Unknown action: $ACTION" >&2
        exit 1
        ;;
esac

if [[ "$ACTION" != "reload" ]]; then
    if [[ "$#" -gt 2 ]]; then
        echo "ERROR: Too many arguments." >&2
        exit 1
    fi

    if [[ ! " ${SERVICES[*]} all " =~ " ${SERVICE} " ]]; then
        echo "ERROR: Unknown service: $SERVICE" >&2
        exit 1
    fi
fi

# ============================================================
# Supervisor
# ============================================================

if ! command -v supervisorctl >/dev/null 2>&1; then
    echo "ERROR: supervisorctl is not installed." >&2
    exit 1
fi

# ============================================================
# Service Management
# ============================================================

run_service() {
    local service="$1"

    supervisorctl "$ACTION" "${APP_NAME}_${service}"
}

# ============================================================
# Main
# ============================================================

main() {

    case "$ACTION" in

        start|stop|restart|status)

            if [[ "$SERVICE" == "all" ]]; then
                echo "${ACTION^}ing $APP_NAME services..."

                for service in "${SERVICES[@]}"; do
                    run_service "$service"
                done
            else
                echo "${ACTION^}ing $APP_NAME $SERVICE..."

                run_service "$SERVICE"
            fi
            ;;

        reload)
            echo "Reloading Supervisor configuration..."

            supervisorctl reread
            supervisorctl update
            ;;

    esac
}

main
