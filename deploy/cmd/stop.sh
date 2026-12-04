#!/bin/bash

set -o errexit
set -o pipefail
set -o nounset

echo "Stopping all services..."

sudo supervisorctl stop djangospice_app
sudo supervisorctl stop djangospice_queue
sudo supervisorctl stop djangospice_schedule
sudo supervisorctl stop djangospice_scheduler
sudo supervisorctl stop djangospice_task

echo "All services have been stopped successfully."

