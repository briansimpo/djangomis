#!/bin/bash

set -o errexit
set -o pipefail
set -o nounset

echo "Restarting all services..."

sudo supervisorctl stop djangospice_app
sudo supervisorctl stop djangospice_queue
sudo supervisorctl stop djangospice_schedule
sudo supervisorctl stop djangospice_scheduler
sudo supervisorctl stop djangospice_task

sudo supervisorctl start djangospice_app
sudo supervisorctl start djangospice_queue
sudo supervisorctl start djangospice_schedule
sudo supervisorctl start djangospice_scheduler
sudo supervisorctl start djangospice_task

echo "All services have been restarted successfully."
