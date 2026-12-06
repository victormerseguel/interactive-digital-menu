"""Authenticated request context."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.domain.auth import Permission, Role, ensure_permission


@dataclass(frozen=True, slots=True)
class AuthContext:
    """Identity of the authenticated user.

    ``restaurant_id`` comes exclusively from the verified session and is the only tenant
    identifier used by administrative use cases.
    """

    user_id: UUID
    restaurant_id: UUID
    role: Role
    session_id: UUID
    session_expires_at: datetime
    csrf_token: str

    def require(self, permission: Permission) -> None:
        ensure_permission(self.role, permission)
