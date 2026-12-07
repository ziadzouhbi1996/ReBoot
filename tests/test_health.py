import pytest

from apps.core.tasks import ping


@pytest.mark.django_db
def test_health_endpoint(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": True, "cache": True}


def test_celery_ping_task():
    # Tasks run eagerly in test settings
    assert ping.delay().get(timeout=5) == "pong"


@pytest.mark.django_db
def test_create_user_with_email(django_user_model):
    user = django_user_model.objects.create_user(email="Ali@Example.com", password="s3cret-pass")
    assert user.email == "Ali@example.com"
    assert user.check_password("s3cret-pass")
    assert not user.is_staff
