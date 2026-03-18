#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
APP_PORT="${APP_PORT:-8000}"
MAX_ATTEMPTS="${MAX_ATTEMPTS:-30}"

cd "$REPO_ROOT"

docker compose up -d --build

for attempt in $(seq 1 "$MAX_ATTEMPTS"); do
  if curl -fsS "http://localhost:${APP_PORT}/health/ready" >/dev/null; then
    echo "Application is ready."
    docker compose exec -T app bash ./scripts/seed_data.sh
    echo "CareOps Platform is available on:"
    echo "  API:        http://localhost:${APP_PORT}"
    echo "  Prometheus: http://localhost:9090"
    echo "  Grafana:    http://localhost:3000"
    exit 0
  fi

  echo "Waiting for application readiness (${attempt}/${MAX_ATTEMPTS})..."
  sleep 2
done

echo "Application did not become ready in time." >&2
exit 1
