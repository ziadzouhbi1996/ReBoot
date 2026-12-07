"""JSON Web Tokens for the API (used by the Next.js front-end and future mobile apps).

- access token: short-lived, sent as `Authorization: Bearer <token>`
- refresh token: long-lived, exchanged for new access tokens
Both carry the user's `token_version`; increasing it (logout) invalidates every token.
"""

import uuid
from datetime import timedelta

import jwt
from django.conf import settings
from django.utils import timezone
from ninja.security import HttpBearer

ALGORITHM = "HS256"
ACCESS = "access"
REFRESH = "refresh"


class TokenError(Exception):
    pass


def _encode(user, token_type: str, lifetime: timedelta) -> str:
    now = timezone.now()
    payload = {
        "sub": str(user.public_id),
        "type": token_type,
        "ver": user.token_version,
        "iat": int(now.timestamp()),
        "exp": int((now + lifetime).timestamp()),
        "jti": uuid.uuid4().hex,
    }
    return jwt.encode(payload, settings.JWT_SIGNING_KEY, algorithm=ALGORITHM)


def issue_tokens(user) -> dict[str, str]:
    return {
        "access": _encode(user, ACCESS, settings.JWT_ACCESS_LIFETIME),
        "refresh": _encode(user, REFRESH, settings.JWT_REFRESH_LIFETIME),
    }


def issue_access_token(user) -> str:
    return _encode(user, ACCESS, settings.JWT_ACCESS_LIFETIME)


def user_from_token(token: str, expected_type: str):
    from .models import User

    try:
        payload = jwt.decode(token, settings.JWT_SIGNING_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError as exc:
        raise TokenError("Invalid or expired token.") from exc

    if payload.get("type") != expected_type:
        raise TokenError("Wrong token type.")

    user = User.objects.filter(public_id=payload.get("sub"), is_active=True).first()
    if user is None or user.token_version != payload.get("ver"):
        raise TokenError("Token is no longer valid.")
    return user


class JWTAuth(HttpBearer):
    """Ninja auth: any signed-in, active user."""

    def authenticate(self, request, token):
        try:
            user = user_from_token(token, ACCESS)
        except TokenError:
            return None
        request.user = user
        return user


class StaffAuth(JWTAuth):
    """Ninja auth: staff members only (back-office endpoints)."""

    def authenticate(self, request, token):
        user = super().authenticate(request, token)
        return user if user is not None and user.is_staff else None
