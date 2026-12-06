"""Converts domain entities to response schemas (ORM objects are never exposed)."""

from app.application.context import AuthContext
from app.domain.auth import ROLE_PERMISSIONS, User
from app.domain.restaurants import Restaurant
from app.infrastructure.config import Settings

from .schemas.auth import SessionResponse, UserResponse
from .schemas.restaurants import RestaurantResponse


def media_url(settings: Settings, key: str | None) -> str | None:
    if not key:
        return None
    return f"{settings.media_public_base_url.rstrip('/')}/{key}"


def restaurant_response(restaurant: Restaurant, settings: Settings) -> RestaurantResponse:
    return RestaurantResponse.model_validate(restaurant).model_copy(
        update={"logo_url": media_url(settings, restaurant.logo_key)}
    )


def session_response(
    user: User, restaurant: Restaurant, settings: Settings, context: AuthContext | None = None
) -> SessionResponse:
    return SessionResponse(
        user=UserResponse.model_validate(user),
        restaurant=restaurant_response(restaurant, settings),
        permissions=sorted(p.value for p in ROLE_PERMISSIONS[user.role]),
        expires_at=context.session_expires_at if context else None,
    )
