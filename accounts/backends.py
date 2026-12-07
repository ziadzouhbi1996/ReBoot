from django.contrib.auth.backends import ModelBackend

from .models import User
from .services import find_user_by_identifier


class IdentifierBackend(ModelBackend):
    """Log in with email, username or phone number (API and Django admin)."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        identifier = username or kwargs.get(User.USERNAME_FIELD)
        if not identifier or password is None:
            return None

        user = find_user_by_identifier(identifier)
        if user is None:
            # Run the hasher anyway so response time doesn't reveal unknown accounts
            User().set_password(password)
            return None

        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
