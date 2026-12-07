import json

import pytest

from accounts import services
from accounts.models import User

REGISTER_URL = "/api/v1/auth/register"
LOGIN_URL = "/api/v1/auth/login"
GOOGLE_URL = "/api/v1/auth/google"
REFRESH_URL = "/api/v1/auth/refresh"
LOGOUT_URL = "/api/v1/auth/logout"
ME_URL = "/api/v1/auth/me"
PROFILE_URL = "/api/v1/auth/me/profile"

VALID_REGISTRATION = {
    "first_name": "Ziad",
    "middle_name": "Fouad",
    "last_name": "Haddad",
    "username": "Ziad.H",
    "email": "Ziad@Example.com",
    "phone_number": "70 123 456",
    "password": "LaptopsAreGreat-2026",
}


def post(client, url, data, **extra):
    return client.post(url, data=json.dumps(data), content_type="application/json", **extra)


def bearer(token):
    return {"HTTP_AUTHORIZATION": f"Bearer {token}"}


@pytest.fixture
def registered(client):
    response = post(client, REGISTER_URL, VALID_REGISTRATION)
    assert response.status_code == 201, response.json()
    return response.json()


# --------------------------------------------------------------------------- model / manager
@pytest.mark.django_db
def test_create_user_with_email(django_user_model):
    user = django_user_model.objects.create_user(email="Ali@Example.com", password="s3cret-pass")
    assert user.email == "Ali@example.com"
    assert user.check_password("s3cret-pass")
    assert not user.is_staff
    assert not user.profile_complete


@pytest.mark.django_db
def test_create_superuser(django_user_model):
    admin = django_user_model.objects.create_superuser(email="admin@reboot.lb", password="pass")
    assert admin.is_staff
    assert admin.is_superuser


def test_normalize_lebanese_phone_numbers():
    assert services.normalize_phone("70 123 456") == "+96170123456"
    assert services.normalize_phone("03-123456") == "+9613123456"
    assert services.normalize_phone("+961 71 123 456") == "+96171123456"
    with pytest.raises(ValueError):
        services.normalize_phone("12")


# --------------------------------------------------------------------------- register
@pytest.mark.django_db
def test_register_creates_complete_account(registered):
    user = registered["user"]
    assert registered["access"] and registered["refresh"]
    assert registered["created"] is True
    assert user["email"] == "ziad@example.com"
    assert user["username"] == "ziad.h"
    assert user["phone_number"] == "+96170123456"
    assert user["middle_name"] == "Fouad"
    assert user["profile_complete"] is True
    assert user["missing_fields"] == []


@pytest.mark.django_db
def test_register_rejects_duplicates(client, registered):
    again = {**VALID_REGISTRATION, "username": "ZIAD.h", "email": "ziad@example.com"}
    response = post(client, REGISTER_URL, again)
    assert response.status_code == 400
    errors = response.json()["errors"]
    assert "username" in errors
    assert "email" in errors
    assert "phone_number" in errors


@pytest.mark.django_db
def test_register_validates_fields(client):
    bad = {
        **VALID_REGISTRATION,
        "username": "a",
        "email": "not-an-email",
        "phone_number": "123",
        "first_name": " ",
        "password": "123",
    }
    response = post(client, REGISTER_URL, bad)
    assert response.status_code == 400
    errors = response.json()["errors"]
    assert {"username", "email", "phone_number", "first_name", "password"} <= set(errors)


# --------------------------------------------------------------------------- login
@pytest.mark.django_db
@pytest.mark.parametrize("identifier", ["ziad@example.com", "Ziad.H", "70123456", "+96170123456"])
def test_login_with_email_username_or_phone(client, registered, identifier):
    response = post(
        client, LOGIN_URL, {"identifier": identifier, "password": VALID_REGISTRATION["password"]}
    )
    assert response.status_code == 200, response.json()
    assert response.json()["user"]["username"] == "ziad.h"


@pytest.mark.django_db
def test_login_wrong_password(client, registered):
    response = post(client, LOGIN_URL, {"identifier": "ziad.h", "password": "wrong"})
    assert response.status_code == 401


# --------------------------------------------------------------------------- tokens
@pytest.mark.django_db
def test_me_requires_token(client):
    assert client.get(ME_URL).status_code == 401


@pytest.mark.django_db
def test_me_refresh_and_logout(client, registered):
    assert client.get(ME_URL, **bearer(registered["access"])).status_code == 200

    response = post(client, REFRESH_URL, {"refresh": registered["refresh"]})
    assert response.status_code == 200
    new_access = response.json()["access"]
    assert client.get(ME_URL, **bearer(new_access)).status_code == 200

    assert post(client, LOGOUT_URL, {"refresh": registered["refresh"]}).status_code == 204
    # Every token is now invalid
    assert client.get(ME_URL, **bearer(new_access)).status_code == 401
    assert post(client, REFRESH_URL, {"refresh": registered["refresh"]}).status_code == 401


@pytest.mark.django_db
def test_access_token_cannot_be_used_as_refresh(client, registered):
    response = post(client, REFRESH_URL, {"refresh": registered["access"]})
    assert response.status_code == 401


# --------------------------------------------------------------------------- google
GOOGLE_INFO = {
    "sub": "google-123",
    "email": "Rana@Gmail.com",
    "email_verified": True,
    "given_name": "Rana",
    "family_name": "Khoury",
}


@pytest.fixture
def fake_google(monkeypatch, settings):
    settings.GOOGLE_CLIENT_ID = "test-client-id.apps.googleusercontent.com"
    monkeypatch.setattr(services, "verify_google_credential", lambda credential: GOOGLE_INFO)


@pytest.mark.django_db
def test_google_not_configured(client, settings):
    settings.GOOGLE_CLIENT_ID = ""
    assert post(client, GOOGLE_URL, {"credential": "x"}).status_code == 503


@pytest.mark.django_db
def test_google_sign_up_then_complete_profile(client, fake_google):
    response = post(client, GOOGLE_URL, {"credential": "token"})
    assert response.status_code == 201
    body = response.json()
    assert body["created"] is True
    assert body["user"]["email"] == "rana@gmail.com"
    assert body["user"]["first_name"] == "Rana"
    assert body["user"]["has_password"] is False
    assert body["user"]["has_google"] is True
    assert body["user"]["profile_complete"] is False
    assert set(body["user"]["missing_fields"]) == {"username", "phone_number"}

    profile = {
        "first_name": "Rana",
        "middle_name": "",
        "last_name": "Khoury",
        "username": "rana_k",
        "phone_number": "+961 3 123 456",
    }
    response = client.patch(
        PROFILE_URL,
        data=json.dumps(profile),
        content_type="application/json",
        **bearer(body["access"]),
    )
    assert response.status_code == 200, response.json()
    assert response.json()["profile_complete"] is True

    # Signing in again returns the same account
    response = post(client, GOOGLE_URL, {"credential": "token"})
    assert response.status_code == 200
    assert response.json()["created"] is False
    assert User.objects.count() == 1


@pytest.mark.django_db
def test_google_links_existing_email_account(client, fake_google):
    User.objects.create_user(email="rana@gmail.com", password="LaptopsAreGreat-2026")
    response = post(client, GOOGLE_URL, {"credential": "token"})
    assert response.status_code == 200
    assert User.objects.get().google_sub == "google-123"


@pytest.mark.django_db
def test_google_invalid_token(client, monkeypatch, settings):
    settings.GOOGLE_CLIENT_ID = "test-client-id"

    def reject(credential):
        raise ValueError("bad token")

    monkeypatch.setattr(services, "verify_google_credential", reject)
    assert post(client, GOOGLE_URL, {"credential": "bad"}).status_code == 401
