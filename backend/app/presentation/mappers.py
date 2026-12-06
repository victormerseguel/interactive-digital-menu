"""Converts domain entities to response schemas (ORM objects are never exposed)."""

from uuid import UUID

from app.application.context import AuthContext
from app.application.publications import PublicationView
from app.domain.auth import ROLE_PERMISSIONS, User
from app.domain.media import MediaAsset
from app.domain.publications import Slide, is_publicly_visible
from app.domain.restaurants import Restaurant
from app.infrastructure.config import Settings

from .schemas.auth import SessionResponse, UserResponse
from .schemas.media import MediaResponse
from .schemas.publications import PublicationProduct, PublicationResponse, SlideResponse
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


def media_response(asset: MediaAsset, settings: Settings, *, in_use: bool = False) -> MediaResponse:
    return MediaResponse(
        id=asset.id,
        url=media_url(settings, asset.storage_key) or "",
        kind=asset.kind,
        mime_type=asset.mime_type,
        size_bytes=asset.size_bytes,
        width=asset.width,
        height=asset.height,
        original_name=asset.original_name,
        in_use=in_use,
        created_at=asset.created_at,
    )


def slide_response(slide: Slide, settings: Settings, media_ids: dict[str, UUID]) -> SlideResponse:
    return SlideResponse(
        id=slide.id,
        content_type=slide.content_type,
        media_id=media_ids.get(slide.media_key) if slide.media_key else None,
        media_url=media_url(settings, slide.media_key),
        mime_type=slide.mime_type,
        poster_id=media_ids.get(slide.poster_key) if slide.poster_key else None,
        poster_url=media_url(settings, slide.poster_key),
        alt_text=slide.alt_text,
        caption=slide.caption,
        display_order=slide.display_order,
    )


def publication_response(
    view: PublicationView, settings: Settings, *, restaurant_active: bool
) -> PublicationResponse:
    p, product, category = view.publication, view.product, view.category
    return PublicationResponse(
        id=p.id,
        product=PublicationProduct(
            id=product.id,
            name=product.name,
            description=product.description,
            ingredients=product.ingredients,
            allergens=product.allergens,
            additional_info=product.additional_info,
            price=product.price,
            is_available=product.is_available,
            is_active=product.is_active,
            category_id=category.id,
            category_name=category.name,
            category_active=category.is_active,
        ),
        display_order=p.display_order,
        is_active=p.is_active,
        is_public=is_publicly_visible(
            restaurant_active=restaurant_active,
            category_active=category.is_active,
            product_active=product.is_active,
            publication_active=p.is_active,
        ),
        slides=[slide_response(s, settings, view.media_ids) for s in view.slides],
        created_at=p.created_at,
        updated_at=p.updated_at,
    )
