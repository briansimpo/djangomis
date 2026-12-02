#!/bin/bash

set -o errexit
set -o pipefail
set -o nounset

echo "Starting all services..."

sudo supervisorctl start djangospice_server
sudo supervisorctl start djangospice_queue
sudo supervisorctl start djangospice_schedule
sudo supervisorctl start djangospice_worker
sudo supervisorctl start djangospice_beat

echo "All services have been started successfully."

