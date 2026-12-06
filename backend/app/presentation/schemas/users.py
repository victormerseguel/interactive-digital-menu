from pydantic import EmailStr, Field

from app.domain.auth import Role

from .common import Password, RequestModel


class UserCreateRequest(RequestModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: Password
    role: Role


class UserUpdateRequest(RequestModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    role: Role | None = None
    is_active: bool | None = None
