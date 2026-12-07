from django.core.cache import cache
from django.db import connection
from ninja import Router, Schema

router = Router(tags=["system"])


class HealthOut(Schema):
    status: str
    database: bool
    cache: bool


def _database_ok() -> bool:
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return True
    except Exception:
        return False


def _cache_ok() -> bool:
    try:
        cache.set("healthcheck", "ok", timeout=5)
        return cache.get("healthcheck") == "ok"
    except Exception:
        return False


@router.get("/health", response={200: HealthOut, 503: HealthOut}, auth=None)
def health(request):
    """Used by Docker / the hosting platform to check the service is alive."""
    db, cache_ok = _database_ok(), _cache_ok()
    healthy = db and cache_ok
    body = {"status": "ok" if healthy else "degraded", "database": db, "cache": cache_ok}
    return (200 if healthy else 503), body
