#!/bin/bash

set -o errexit
set -o pipefail
set -o nounset

echo "Restarting all services..."

sudo supervisorctl stop djangospice_server
sudo supervisorctl stop djangospice_queue
sudo supervisorctl stop djangospice_schedule
sudo supervisorctl stop djangospice_worker
sudo supervisorctl stop djangospice_beat

sudo supervisorctl start djangospice_server
sudo supervisorctl start djangospice_queue
sudo supervisorctl start djangospice_schedule
sudo supervisorctl start djangospice_worker
sudo supervisorctl start djangospice_beat

echo "All services have been restarted successfully."
