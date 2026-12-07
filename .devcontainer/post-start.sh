#!/usr/bin/env bash
# Runs every time the codespace starts: waits for Docker, then starts the stack.
set -euo pipefail

for _ in $(seq 1 30); do
  docker info > /dev/null 2>&1 && break
  sleep 2
done

docker compose up -d

echo "ReBoot is starting:"
if [ -n "${CODESPACE_NAME:-}" ]; then
  domain="${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}"
  echo "  Website:  https://${CODESPACE_NAME}-3000.${domain}/ (first start: wait ~1 min for npm install)"
  echo "  Admin:    https://${CODESPACE_NAME}-8000.${domain}/admin/"
  echo "  API docs: https://${CODESPACE_NAME}-8000.${domain}/api/v1/docs"
else
  echo "  Website:  http://localhost:3000/"
  echo "  Admin:    http://localhost:8000/admin/"
  echo "  API docs: http://localhost:8000/api/v1/docs"
fi
