from celery import shared_task


@shared_task
def ping() -> str:
    """Smoke test for the Celery worker: ping.delay().get(timeout=10) -> 'pong'."""
    return "pong"
