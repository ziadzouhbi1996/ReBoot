"""Account business logic: registration, lookups, Google sign-in, profile completion."""

import re

import phonenumbers
from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import Q

from .exceptions import FieldErrors
from .models import USERNAME_PATTERN, User

NAME_MAX_LENGTH = 150


# --------------------------------------------------------------------------- normalizers
def normalize_phone(raw: str) -> str:
    """Return the number in E.164 format (+96170123456) or raise ValueError.

    Local numbers without a country code use PHONE_DEFAULT_REGION (Lebanon by default).
    """
    try:
        number = phonenumbers.parse(raw, settings.PHONE_DEFAULT_REGION)
    except phonenumbers.NumberParseException as exc:
        raise ValueError("Enter a valid phone number.") from exc
    if not phonenumbers.is_valid_number(number):
        raise ValueError("Enter a valid phone number.")
    return phonenumbers.format_number(number, phonenumbers.PhoneNumberFormat.E164)


def normalize_username(raw: str) -> str:
    return raw.strip().lower()


def normalize_email(raw: str) -> str:
    return raw.strip().lower()


# --------------------------------------------------------------------------- lookups
def find_user_by_identifier(identifier: str) -> User | None:
    """Find a user by email, username or phone number."""
    identifier = identifier.strip()
    if not identifier:
        return None
    if "@" in identifier:
        return User.objects.filter(email__iexact=identifier).first()

    user = User.objects.filter(username__iexact=identifier).first()
    if user is not None:
        return user

    try:
        phone = normalize_phone(identifier)
    except ValueError:
        return None
    return User.objects.filter(phone_number=phone).first()


# --------------------------------------------------------------------------- validation
def _validate_profile(
    data: dict, errors: dict[str, list[str]], exclude_user_id: int | None = None
) -> dict:
    """Validate and normalize username, names and phone. Adds problems to `errors`."""
    cleaned: dict = {}
    others = User.objects.exclude(pk=exclude_user_id) if exclude_user_id else User.objects

    username = normalize_username(data.get("username", ""))
    if not username:
        errors.setdefault("username", []).append("Choose a username.")
    elif not re.fullmatch(USERNAME_PATTERN, username):
        errors.setdefault("username", []).append(
            "Use 3-30 characters: letters, numbers, dots and underscores."
        )
    elif others.filter(username__iexact=username).exists():
        errors.setdefault("username", []).append("This username is already taken.")
    cleaned["username"] = username

    for field, label in (("first_name", "first name"), ("last_name", "last name")):
        value = data.get(field, "").strip()
        if not value:
            errors.setdefault(field, []).append(f"Enter your {label}.")
        elif len(value) > NAME_MAX_LENGTH:
            errors.setdefault(field, []).append(f"Keep it under {NAME_MAX_LENGTH} characters.")
        cleaned[field] = value

    middle_name = data.get("middle_name", "").strip()
    if len(middle_name) > NAME_MAX_LENGTH:
        errors.setdefault("middle_name", []).append(f"Keep it under {NAME_MAX_LENGTH} characters.")
    cleaned["middle_name"] = middle_name

    raw_phone = data.get("phone_number", "").strip()
    if not raw_phone:
        errors.setdefault("phone_number", []).append("Enter your phone number.")
    else:
        try:
            phone = normalize_phone(raw_phone)
        except ValueError as exc:
            errors.setdefault("phone_number", []).append(str(exc))
        else:
            if others.filter(phone_number=phone).exists():
                errors.setdefault("phone_number", []).append(
                    "An account with this phone number already exists."
                )
            cleaned["phone_number"] = phone

    return cleaned


# --------------------------------------------------------------------------- actions
def register_user(*, email: str, password: str, **profile) -> User:
    errors: dict[str, list[str]] = {}

    email = normalize_email(email)
    try:
        validate_email(email)
    except ValidationError:
        errors.setdefault("email", []).append("Enter a valid email address.")
    else:
        if User.objects.filter(email__iexact=email).exists():
            errors.setdefault("email", []).append("An account with this email already exists.")

    cleaned = _validate_profile(profile, errors)

    try:
        validate_password(password, user=User(email=email, **cleaned))
    except ValidationError as exc:
        errors.setdefault("password", []).extend(exc.messages)

    if errors:
        raise FieldErrors(errors)

    with transaction.atomic():
        return User.objects.create_user(email=email, password=password, **cleaned)


def complete_profile(user: User, data: dict) -> User:
    errors: dict[str, list[str]] = {}
    cleaned = _validate_profile(data, errors, exclude_user_id=user.pk)
    if errors:
        raise FieldErrors(errors)

    for field, value in cleaned.items():
        setattr(user, field, value)
    user.save(update_fields=[*cleaned.keys()])
    return user


def verify_google_credential(credential: str) -> dict:
    """Verify a Google Identity Services ID token. Raises ValueError if invalid."""
    from google.auth.transport import requests as google_requests
    from google.oauth2 import id_token

    info = id_token.verify_oauth2_token(
        credential, google_requests.Request(), settings.GOOGLE_CLIENT_ID
    )
    if not info.get("email") or not info.get("email_verified"):
        raise ValueError("Google account email is not verified.")
    return info


def sign_in_with_google(credential: str) -> tuple[User, bool]:
    """Return (user, created). Links Google to an existing account with the same email."""
    info = verify_google_credential(credential)
    sub = info["sub"]
    email = normalize_email(info["email"])

    user = User.objects.filter(Q(google_sub=sub) | Q(email__iexact=email)).first()
    if user is not None:
        if not user.google_sub:
            user.google_sub = sub
            user.save(update_fields=["google_sub"])
        return user, False

    user = User(
        email=email,
        google_sub=sub,
        first_name=(info.get("given_name") or "")[:NAME_MAX_LENGTH],
        last_name=(info.get("family_name") or "")[:NAME_MAX_LENGTH],
    )
    user.set_unusable_password()
    user.save()
    return user, True


def sign_out_everywhere(user: User) -> None:
    User.objects.filter(pk=user.pk).update(token_version=user.token_version + 1)
