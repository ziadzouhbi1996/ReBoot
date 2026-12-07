from uuid import UUID

from ninja import Schema


class RegisterIn(Schema):
    first_name: str
    middle_name: str = ""
    last_name: str
    username: str
    email: str
    phone_number: str
    password: str


class LoginIn(Schema):
    identifier: str  # email, username or phone number
    password: str


class GoogleIn(Schema):
    credential: str  # ID token from Google Identity Services


class RefreshIn(Schema):
    refresh: str


class CompleteProfileIn(Schema):
    first_name: str
    middle_name: str = ""
    last_name: str
    username: str
    phone_number: str


class UserOut(Schema):
    id: UUID
    email: str
    username: str | None
    first_name: str
    middle_name: str
    last_name: str
    phone_number: str | None
    preferred_language: str
    is_staff: bool
    has_password: bool
    has_google: bool
    profile_complete: bool
    missing_fields: list[str]

    @staticmethod
    def resolve_id(obj) -> UUID:
        return obj.public_id

    @staticmethod
    def resolve_has_password(obj) -> bool:
        return obj.has_usable_password()

    @staticmethod
    def resolve_has_google(obj) -> bool:
        return bool(obj.google_sub)

    @staticmethod
    def resolve_missing_fields(obj) -> list[str]:
        return obj.missing_profile_fields


class AuthOut(Schema):
    access: str
    refresh: str
    user: UserOut
    created: bool = False


class AccessOut(Schema):
    access: str


class ErrorOut(Schema):
    detail: str
