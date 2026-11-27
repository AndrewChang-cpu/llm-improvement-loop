#!/bin/bash
# Run the given command once fewer than 2 RQ3 dev jobs (loops or simplifications) are running.
cd "$(dirname "$0")/../.."
until [ "$(pgrep -f 'bash [^ ]*rq3-dev/run-feature.sh' | wc -l)" -lt 2 ]; do sleep 60; done
exec "$@"
