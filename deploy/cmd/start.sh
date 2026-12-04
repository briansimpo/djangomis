#!/bin/bash

set -o errexit
set -o pipefail
set -o nounset

echo "Starting all services..."

sudo supervisorctl start djangospice_app
sudo supervisorctl start djangospice_queue
sudo supervisorctl start djangospice_schedule
sudo supervisorctl start djangospice_scheduler
sudo supervisorctl start djangospice_task


echo "All services have been started successfully."

