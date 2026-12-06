from uuid import UUID

from app.domain.publications import ContentType

from .common import ResponseModel
from .products import Money


class PublicCategory(ResponseModel):
    id: UUID
    name: str


class PublicRestaurantResponse(ResponseModel):
    name: str
    slug: str
    description: str | None
    logo_url: str | None
    primary_color: str | None
    accent_color: str | None
    currency: str
    categories: list[PublicCategory]


class PublicProduct(ResponseModel):
    id: UUID
    name: str
    description: str
    ingredients: str
    allergens: str
    additional_info: str | None
    price: Money
    is_available: bool


class PublicSlide(ResponseModel):
    id: UUID
    content_type: ContentType
    media_url: str | None
    mime_type: str | None
    poster_url: str | None
    alt_text: str | None
    caption: str | None


class PublicFeedItem(ResponseModel):
    id: UUID
    product: PublicProduct
    category: PublicCategory
    slides: list[PublicSlide]


class PublicFeedPage(ResponseModel):
    items: list[PublicFeedItem]
    total: int
    offset: int
    limit: int
