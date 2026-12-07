#!/bin/sh
set -e

# Run migrations on start when asked (the web service sets DJANGO_MIGRATE=1)
if [ "${DJANGO_MIGRATE:-0}" = "1" ]; then
    python manage.py migrate --noinput
fi

# Collect static files in production
if [ "${DJANGO_COLLECTSTATIC:-0}" = "1" ]; then
    python manage.py collectstatic --noinput
fi

exec "$@"
