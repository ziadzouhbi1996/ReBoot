#!/usr/bin/env bash
# Runs once when the codespace / dev container is created.
set -euo pipefail

echo "==> Installing uv"
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"

echo "==> Creating .env"
if [ ! -f .env ]; then
  cp .env.example .env
  secret=$(python -c "import secrets; print(secrets.token_urlsafe(50))")
  sed -i "s|^DJANGO_SECRET_KEY=.*|DJANGO_SECRET_KEY=${secret}|" .env
fi

# Allow the public Codespaces URLs (https://<codespace>-8000.app.github.dev)
if [ -n "${CODESPACE_NAME:-}" ]; then
  domain="${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}"
  api="https://${CODESPACE_NAME}-8000.${domain}"
  web="https://${CODESPACE_NAME}-3000.${domain}"
  sed -i "s|^DJANGO_ALLOWED_HOSTS=.*|DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0,web,.${domain}|" .env
  sed -i "s|^DJANGO_CSRF_TRUSTED_ORIGINS=.*|DJANGO_CSRF_TRUSTED_ORIGINS=http://localhost:8000,http://localhost:3000,${api},${web}|" .env
  sed -i "s|^CORS_ALLOWED_ORIGINS=.*|CORS_ALLOWED_ORIGINS=http://localhost:3000,${web}|" .env
fi

echo "==> Installing Python dependencies into .venv (for VS Code IntelliSense)"
uv sync

echo "==> Installing git hooks"
uv run pre-commit install || true

echo "==> Building Docker images"
docker compose build

echo "==> Done. The stack starts automatically; see README.md → GitHub Codespaces."
