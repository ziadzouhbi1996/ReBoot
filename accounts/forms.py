from django.contrib.auth.forms import UserChangeForm as DjangoUserChangeForm
from django.contrib.auth.forms import UserCreationForm as DjangoUserCreationForm

from .models import User


class _OptionalUniqueFieldsMixin:
    """Save empty username / phone as NULL (several users may have none) and normalize."""

    def clean_username(self):
        value = (self.cleaned_data.get("username") or "").strip().lower()
        return value or None

    def clean_phone_number(self):
        value = (self.cleaned_data.get("phone_number") or "").strip()
        return value or None


class UserCreationForm(_OptionalUniqueFieldsMixin, DjangoUserCreationForm):
    class Meta:
        model = User
        fields = ("email",)


class UserChangeForm(_OptionalUniqueFieldsMixin, DjangoUserChangeForm):
    class Meta:
        model = User
        fields = "__all__"
