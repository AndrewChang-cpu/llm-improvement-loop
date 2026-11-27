#!/bin/bash
# Start each job line of FILE (arguments for run-feature.sh) once no other job run and at
# least 20% of memory is free.
cd "$(dirname "$0")/../.."
free() { memory_pressure | awk '/free percentage/ {print $5+0}'; }
while read -r line; do
  [ -z "$line" ] && continue
  until [ "$(pgrep -f 'bash [^ ]*rq3-dev/run-feature.sh|simplify_specifications.py .experiments/rq3-dev/v5/results' | wc -l)" -lt 1 ] && [ "$(free)" -ge 20 ]; do sleep 60; done
  set -- $line
  nohup .experiments/rq3-dev/run-feature.sh "$@" >> "$2/driver-$4.log" 2>&1 &
  sleep 10
done < "$1"
