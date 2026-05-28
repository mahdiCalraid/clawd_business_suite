#!/bin/bash
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
COMPOSE_FILE="$DIR/docker-compose.yml"
ROOT_URL="${ROOT_URL:-http://localhost:3000/api/info}"

echo "Starting Rocket.Chat showcase stack"
docker compose -f "$COMPOSE_FILE" up -d rocketchat mongodb mongodb-init nats prometheus loki grafana

for i in $(seq 1 24); do
  code=$(curl -s -o /dev/null -w "%{http_code}" "$ROOT_URL" || true)
  if [ "$code" = "200" ]; then
    echo "Rocket.Chat is live"
    exit 0
  fi
  echo "Waiting for Rocket.Chat ($i/24)"
  sleep 5
done

echo "Rocket.Chat did not become healthy in time"
exit 1

