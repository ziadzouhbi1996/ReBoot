import pytest


@pytest.mark.django_db
def test_create_user_with_email(django_user_model):
    user = django_user_model.objects.create_user(email="Ali@Example.com", password="s3cret-pass")
    assert user.email == "Ali@example.com"
    assert user.check_password("s3cret-pass")
    assert not user.is_staff


@pytest.mark.django_db
def test_create_superuser(django_user_model):
    admin = django_user_model.objects.create_superuser(email="admin@reboot.lb", password="pass")
    assert admin.is_staff
    assert admin.is_superuser
