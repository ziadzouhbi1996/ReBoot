import uuid

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from .managers import UserManager

USERNAME_PATTERN = r"^[a-z0-9_.]{3,30}$"

# Fields a customer must have before the account is considered complete.
# Google sign-ups start without some of them and are asked to fill them in.
REQUIRED_PROFILE_FIELDS = ("username", "first_name", "last_name", "phone_number")


class User(AbstractUser):
    """Customer and staff accounts.

    Customers can log in with their email, username or phone number (see backends.py).
    `email` stays the Django USERNAME_FIELD so `createsuperuser` and the admin keep working.
    """

    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    username = models.CharField(
        _("username"),
        max_length=30,
        unique=True,
        null=True,
        blank=True,
        validators=[
            RegexValidator(
                USERNAME_PATTERN,
                _("3-30 characters: lowercase letters, numbers, dots and underscores."),
            )
        ],
        help_text=_("Stored in lowercase. Empty until a Google sign-up completes the profile."),
    )
    email = models.EmailField(_("email address"), unique=True)
    middle_name = models.CharField(_("middle name"), max_length=150, blank=True)
    phone_number = models.CharField(
        _("phone number"),
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        help_text=_("International format, e.g. +96170123456"),
    )
    preferred_language = models.CharField(
        _("preferred language"),
        max_length=8,
        choices=settings.LANGUAGES,
        default="en",
    )
    google_sub = models.CharField(
        _("Google account ID"),
        max_length=255,
        unique=True,
        null=True,
        blank=True,
        editable=False,
    )
    token_version = models.PositiveIntegerField(
        default=0,
        editable=False,
        help_text=_("Increase to sign the user out of every device."),
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    objects = UserManager()

    class Meta:
        verbose_name = _("user")
        verbose_name_plural = _("users")

    def __str__(self) -> str:
        return self.email

    @property
    def missing_profile_fields(self) -> list[str]:
        return [field for field in REQUIRED_PROFILE_FIELDS if not getattr(self, field)]

    @property
    def profile_complete(self) -> bool:
        return not self.missing_profile_fields
