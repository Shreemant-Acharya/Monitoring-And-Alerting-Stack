#!/usr/bin/env bash
# Helpers to trigger each alert on demand, for demos and testing.
set -euo pipefail

case "${1:-}" in
  down)
    echo "Stopping demo-app -> ServiceDown fires after ~1 minute"
    docker compose stop demo-app
    echo "Bring it back with: docker compose start demo-app"
    ;;
  cpu)
    echo "Burning CPU for 5 minutes -> HighCPUUsage fires after ~2 minutes"
    docker run --rm -d --name cpu-burn alpine sh -c \
      'for i in $(seq $(nproc)); do (timeout 300 sh -c "while :; do :; done" &) ; done; sleep 300'
    echo "Stop early with: docker rm -f cpu-burn"
    ;;
  errors)
    echo "Sending an error burst -> HighErrorRate fires after ~2 minutes"
    for _ in $(seq 1 600); do curl -s -o /dev/null localhost:5000/error; sleep 0.2; done
    ;;
  latency)
    echo "Hammering /slow -> HighRequestLatency fires after ~2 minutes"
    for _ in $(seq 1 300); do curl -s -o /dev/null localhost:5000/slow & sleep 0.3; done; wait
    ;;
  *)
    echo "Usage: $0 {down|cpu|errors|latency}"; exit 1 ;;
esac
