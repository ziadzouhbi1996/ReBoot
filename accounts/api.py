"""Authentication endpoints, mounted at /api/v1/auth/."""

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.models import update_last_login
from ninja import Router
from ninja.errors import HttpError
from ninja.throttling import AnonRateThrottle

from . import services
from .schemas import (
    AccessOut,
    AuthOut,
    CompleteProfileIn,
    ErrorOut,
    GoogleIn,
    LoginIn,
    RefreshIn,
    RegisterIn,
    UserOut,
)
from .tokens import REFRESH, JWTAuth, TokenError, issue_access_token, issue_tokens, user_from_token

router = Router(tags=["auth"])

# Slows down password guessing; the rate is configurable in settings.
auth_throttle = [AnonRateThrottle(settings.AUTH_THROTTLE_RATE)]


def _auth_response(user, created: bool = False) -> dict:
    update_last_login(None, user)
    return {**issue_tokens(user), "user": user, "created": created}


@router.post("/register", response={201: AuthOut}, auth=None, throttle=auth_throttle)
def register(request, payload: RegisterIn):
    """Create an account with username, password and profile details."""
    user = services.register_user(**payload.dict())
    return 201, _auth_response(user, created=True)


@router.post("/login", response={200: AuthOut, 401: ErrorOut}, auth=None, throttle=auth_throttle)
def login(request, payload: LoginIn):
    """Log in with email, username or phone number + password."""
    user = authenticate(request, username=payload.identifier, password=payload.password)
    if user is None:
        return 401, {"detail": "Incorrect login details or password."}
    return 200, _auth_response(user)


@router.post(
    "/google",
    response={200: AuthOut, 201: AuthOut, 401: ErrorOut, 503: ErrorOut},
    auth=None,
    throttle=auth_throttle,
)
def google(request, payload: GoogleIn):
    """Sign in or sign up with Google. New accounts must then complete their profile."""
    if not settings.GOOGLE_CLIENT_ID:
        return 503, {"detail": "Google sign-in is not configured."}
    try:
        user, created = services.sign_in_with_google(payload.credential)
    except ValueError:
        return 401, {"detail": "Google sign-in failed. Please try again."}
    if not user.is_active:
        return 401, {"detail": "This account is disabled."}
    return (201 if created else 200), _auth_response(user, created=created)


@router.post("/refresh", response={200: AccessOut, 401: ErrorOut}, auth=None)
def refresh(request, payload: RefreshIn):
    """Exchange a refresh token for a new access token."""
    try:
        user = user_from_token(payload.refresh, REFRESH)
    except TokenError:
        return 401, {"detail": "Session expired. Please log in again."}
    return 200, {"access": issue_access_token(user)}


@router.post("/logout", response={204: None}, auth=None)
def logout(request, payload: RefreshIn):
    """Sign out on every device by invalidating all of the user's tokens."""
    try:
        user = user_from_token(payload.refresh, REFRESH)
    except TokenError:
        return 204, None
    services.sign_out_everywhere(user)
    return 204, None


@router.get("/me", response=UserOut, auth=JWTAuth())
def me(request):
    """The signed-in user's profile."""
    return request.auth


@router.patch("/me/profile", response=UserOut, auth=JWTAuth())
def update_profile(request, payload: CompleteProfileIn):
    """Fill in missing details after a Google sign-up, or update the profile."""
    if (
        payload.username
        and request.auth.username
        and payload.username.strip().lower() != (request.auth.username)
    ):
        raise HttpError(400, "Usernames can't be changed yet.")
    return services.complete_profile(request.auth, payload.dict())
