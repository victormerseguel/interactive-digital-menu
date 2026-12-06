"""Public menu endpoints (no session, no CSRF). Only data meant for consumers is exposed."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, Response

from app.application import public_menu as use_cases
from app.infrastructure.config import Settings
from app.presentation.dependencies import SettingsDep, UowDep
from app.presentation.mappers import media_url
from app.presentation.schemas.common import ERROR_RESPONSES
from app.presentation.schemas.public import (
    PublicCategory,
    PublicFeedItem,
    PublicFeedPage,
    PublicProduct,
    PublicRestaurantResponse,
    PublicSlide,
)

router = APIRouter(prefix="/public/restaurants", tags=["Cardápio público"], responses=ERROR_RESPONSES)

# Short shared cache: availability changes must reach consumers quickly (RF06).
CACHE_CONTROL = "public, max-age=15, stale-while-revalidate=30"


def _item(item: use_cases.FeedItem, settings: Settings) -> PublicFeedItem:
    product = item.product
    return PublicFeedItem(
        id=item.publication.id,
        product=PublicProduct(
            id=product.id,
            name=product.name,
            description=product.description,
            ingredients=product.ingredients,
            allergens=product.allergens,
            additional_info=product.additional_info,
            price=product.price,
            is_available=product.is_available,
        ),
        category=PublicCategory(id=item.category.id, name=item.category.name),
        slides=[
            PublicSlide(
                id=s.id,
                content_type=s.content_type,
                media_url=media_url(settings, s.media_key),
                mime_type=s.mime_type,
                poster_url=media_url(settings, s.poster_key),
                alt_text=s.alt_text,
                caption=s.caption,
            )
            for s in item.slides
        ],
    )


@router.get("/{slug}", response_model=PublicRestaurantResponse)
def get_restaurant(
    slug: str, settings: SettingsDep, uow: UowDep, response: Response
) -> PublicRestaurantResponse:
    """Dados públicos do estabelecimento e categorias com publicações visíveis. Inativo responde 404."""
    menu = use_cases.get_public_menu(uow, slug)
    r = menu.restaurant
    response.headers["Cache-Control"] = CACHE_CONTROL
    return PublicRestaurantResponse(
        name=r.name,
        slug=r.slug,
        description=r.description,
        logo_url=media_url(settings, r.logo_key),
        primary_color=r.primary_color,
        accent_color=r.accent_color,
        currency=r.currency,
        categories=[PublicCategory(id=c.id, name=c.name) for c in menu.categories],
    )


@router.get("/{slug}/feed", response_model=PublicFeedPage)
def get_feed(
    slug: str,
    settings: SettingsDep,
    uow: UowDep,
    response: Response,
    category_id: UUID | None = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=use_cases.MAX_FEED_PAGE)] = 10,
) -> PublicFeedPage:
    """Feed finito e paginado de publicações visíveis, na ordem definida pelo estabelecimento (RF09, RF10)."""
    page = use_cases.get_public_feed(uow, slug, category_id=category_id, offset=offset, limit=limit)
    response.headers["Cache-Control"] = CACHE_CONTROL
    return PublicFeedPage(
        items=[_item(i, settings) for i in page.items], total=page.total, offset=page.offset, limit=page.limit
    )
