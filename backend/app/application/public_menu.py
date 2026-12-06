"""RF08/RF09/RF10 — read-only public menu. No authentication; tenant resolved from the slug."""

from dataclasses import dataclass
from uuid import UUID

from app.domain.categories import Category
from app.domain.exceptions import NotFoundError
from app.domain.products import Product
from app.domain.publications import Publication, Slide
from app.domain.restaurants import Restaurant

from .common import Page
from .ports import UnitOfWork

MAX_FEED_PAGE = 20
NOT_FOUND_MESSAGE = "Cardápio não encontrado ou indisponível no momento."


@dataclass(frozen=True, slots=True)
class PublicMenu:
    restaurant: Restaurant
    categories: list[Category]


@dataclass(frozen=True, slots=True)
class FeedItem:
    publication: Publication
    product: Product
    category: Category
    slides: list[Slide]


def _active_restaurant(uow: UnitOfWork, slug: str) -> Restaurant:
    restaurant = uow.restaurants.get_by_slug(slug.strip().lower())
    # An inactive restaurant answers exactly like a nonexistent one (RF08).
    if restaurant is None or not restaurant.is_active:
        raise NotFoundError(NOT_FOUND_MESSAGE)
    return restaurant


def get_public_menu(uow: UnitOfWork, slug: str) -> PublicMenu:
    with uow:
        restaurant = _active_restaurant(uow, slug)
        return PublicMenu(restaurant, uow.publications.visible_categories(restaurant.id))


def get_public_feed(
    uow: UnitOfWork, slug: str, *, category_id: UUID | None = None, offset: int = 0, limit: int = 10
) -> Page[FeedItem]:
    """Visible publications in menu order. Unavailable products stay in the feed (RF06)."""
    offset = max(0, offset)
    limit = max(1, min(limit, MAX_FEED_PAGE))
    with uow:
        restaurant = _active_restaurant(uow, slug)
        rows, total = uow.publications.list_visible(
            restaurant.id, category_id=category_id, offset=offset, limit=limit
        )
        slides = uow.publications.slides_for(restaurant.id, [p.id for p, _, _ in rows])
        items = [FeedItem(pub, product, category, slides.get(pub.id, [])) for pub, product, category in rows]
    return Page(items=items, total=total, offset=offset, limit=limit)
