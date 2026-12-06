from datetime import datetime
from uuid import UUID

from pydantic import EmailStr, Field, field_validator

from app.domain.auth import Role
from app.domain.restaurants import validate_currency, validate_slug

from .common import LoginPassword, Password, RequestModel, ResponseModel, domain_check
from .restaurants import RestaurantResponse


class RestaurantRegistration(RequestModel):
    name: str = Field(min_length=1, max_length=120, examples=["Mangaba Brunch & Burger"])
    slug: str = Field(examples=["mangaba"])
    currency: str = Field(default="EUR")

    @field_validator("slug")
    @classmethod
    def _slug(cls, value: str) -> str:
        return domain_check(validate_slug, value)

    @field_validator("currency")
    @classmethod
    def _currency(cls, value: str) -> str:
        return domain_check(validate_currency, value)


class OwnerRegistration(RequestModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: Password


class RegisterRequest(RequestModel):
    restaurant: RestaurantRegistration
    owner: OwnerRegistration


class LoginRequest(RequestModel):
    email: str = Field(min_length=1, max_length=254)
    password: LoginPassword


class UserResponse(ResponseModel):
    id: UUID
    name: str
    email: str
    role: Role
    is_active: bool
    created_at: datetime


class SessionResponse(ResponseModel):
    user: UserResponse
    restaurant: RestaurantResponse
    permissions: list[str]
    expires_at: datetime | None = None
