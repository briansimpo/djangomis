#!/bin/bash

set -o errexit
set -o pipefail
set -o nounset

echo "Stopping all services..."

sudo supervisorctl stop djangospice_server
sudo supervisorctl stop djangospice_queue
sudo supervisorctl stop djangospice_schedule
sudo supervisorctl stop djangospice_worker
sudo supervisorctl stop djangospice_beat

echo "All services have been stopped successfully."

