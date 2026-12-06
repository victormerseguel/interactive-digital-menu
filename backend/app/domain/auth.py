"""Users, roles, permissions and credential rules."""

import re
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

from .common import new_id, require_text, utc_now
from .exceptions import DomainValidationError, PermissionDeniedError

PASSWORD_MIN_LENGTH = 12
PASSWORD_MAX_LENGTH = 128
SESSION_DURATION = timedelta(minutes=30)

MAX_FAILED_ATTEMPTS = 5
MAX_FAILED_ATTEMPTS_PER_IP = 30
# Origin-independent cap: bounds password guessing even if the client address is spoofed.
MAX_FAILED_ATTEMPTS_PER_ACCOUNT = 20
LOCKOUT_DURATION = timedelta(minutes=15)


class Role(StrEnum):
    OWNER = "owner"
    MANAGER = "manager"
    EDITOR = "editor"


class Permission(StrEnum):
    VIEW_DASHBOARD = "view_dashboard"
    EDIT_RESTAURANT = "edit_restaurant"
    ADMINISTER_RESTAURANT = "administer_restaurant"  # slug and activation
    MANAGE_USERS = "manage_users"
    MANAGE_CATEGORIES = "manage_categories"
    MANAGE_PRODUCTS = "manage_products"
    CHANGE_AVAILABILITY = "change_availability"
    UPLOAD_MEDIA = "upload_media"
    DELETE_MEDIA = "delete_media"
    MANAGE_PUBLICATIONS = "manage_publications"  # create, edit, reorder, slides
    PUBLISH_PUBLICATIONS = "publish_publications"  # activate / deactivate
    DELETE_PUBLICATIONS = "delete_publications"  # publications and slides


_EDITOR = frozenset(
    {
        Permission.VIEW_DASHBOARD,
        Permission.CHANGE_AVAILABILITY,
        Permission.UPLOAD_MEDIA,
        Permission.MANAGE_PUBLICATIONS,
        Permission.PUBLISH_PUBLICATIONS,
    }
)
_MANAGER = _EDITOR | {
    Permission.EDIT_RESTAURANT,
    Permission.MANAGE_CATEGORIES,
    Permission.MANAGE_PRODUCTS,
    Permission.DELETE_MEDIA,
    Permission.DELETE_PUBLICATIONS,
}
_OWNER = _MANAGER | {Permission.ADMINISTER_RESTAURANT, Permission.MANAGE_USERS}

# Approved permission matrix (docs/requirements.md).
ROLE_PERMISSIONS: dict[Role, frozenset[Permission]] = {
    Role.OWNER: frozenset(_OWNER),
    Role.MANAGER: frozenset(_MANAGER),
    Role.EDITOR: _EDITOR,
}


def has_permission(role: Role, permission: Permission) -> bool:
    return permission in ROLE_PERMISSIONS[role]


def ensure_permission(role: Role, permission: Permission) -> None:
    if not has_permission(role, permission):
        raise PermissionDeniedError("Seu perfil não tem permissão para esta operação.")


_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def normalize_email(email: str) -> str:
    normalized = email.strip().lower()
    if not _EMAIL.match(normalized) or len(normalized) > 254:
        raise DomainValidationError("Informe um email válido.", field="email")
    return normalized


def validate_password(password: str, *, email: str | None = None) -> None:
    if len(password) < PASSWORD_MIN_LENGTH:
        raise DomainValidationError(
            f"A senha deve ter pelo menos {PASSWORD_MIN_LENGTH} caracteres.", field="password"
        )
    if len(password) > PASSWORD_MAX_LENGTH:
        raise DomainValidationError(
            f"A senha deve ter no máximo {PASSWORD_MAX_LENGTH} caracteres.", field="password"
        )
    if not password.strip():
        raise DomainValidationError("A senha não pode conter apenas espaços.", field="password")
    if email and password.strip().lower() == email.strip().lower():
        raise DomainValidationError("A senha não pode ser igual ao email.", field="password")


@dataclass(slots=True)
class User:
    id: UUID
    restaurant_id: UUID
    name: str
    email: str
    password_hash: str
    role: Role
    is_active: bool
    created_at: datetime
    updated_at: datetime

    @classmethod
    def create(cls, *, restaurant_id: UUID, name: str, email: str, password_hash: str, role: Role) -> "User":
        now = utc_now()
        return cls(
            id=new_id(),
            restaurant_id=restaurant_id,
            name=require_text(name, field="name", label="Nome", max_length=120),
            email=normalize_email(email),
            password_hash=password_hash,
            role=role,
            is_active=True,
            created_at=now,
            updated_at=now,
        )


def lockout_remaining(
    recent_failures: list[datetime], now: datetime, *, threshold: int = MAX_FAILED_ATTEMPTS
) -> timedelta | None:
    """Returns the remaining lock time, or ``None`` when attempts are allowed.

    ``recent_failures`` are failure timestamps (any order) for the key being checked,
    counted since its last successful login. A lock applies when ``threshold`` failures
    happened within ``LOCKOUT_DURATION`` of each other and lasts ``LOCKOUT_DURATION``
    after the most recent one.
    """
    if len(recent_failures) < threshold:
        return None
    latest = sorted(recent_failures, reverse=True)[:threshold]
    newest, oldest = latest[0], latest[-1]
    if newest - oldest > LOCKOUT_DURATION:
        return None
    remaining = newest + LOCKOUT_DURATION - now
    return remaining if remaining > timedelta(0) else None
