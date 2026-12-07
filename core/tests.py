import pytest

from core.tasks import ping


@pytest.mark.django_db
def test_health_endpoint(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": True, "cache": True}


def test_celery_ping_task():
    # Tasks run eagerly under tests (see TESTING in reboot/settings.py)
    assert ping.delay().get(timeout=5) == "pong"
