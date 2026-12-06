from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.domain.publications import ALT_TEXT_MAX, CAPTION_MAX, ContentType

from .common import RequestModel, ResponseModel
from .products import Money


class SlideResponse(ResponseModel):
    id: UUID
    content_type: ContentType
    media_id: UUID | None = None
    media_url: str | None = None
    mime_type: str | None
    poster_id: UUID | None = None
    poster_url: str | None = None
    alt_text: str | None
    caption: str | None
    display_order: int


class PublicationProduct(ResponseModel):
    id: UUID
    name: str
    description: str
    ingredients: str
    allergens: str
    additional_info: str | None
    price: Money
    is_available: bool
    is_active: bool
    category_id: UUID
    category_name: str
    category_active: bool


class PublicationResponse(ResponseModel):
    id: UUID
    product: PublicationProduct
    display_order: int
    is_active: bool
    is_public: bool = Field(
        description="Visível no cardápio público (estabelecimento, categoria, produto e publicação ativos)."
    )
    slides: list[SlideResponse]
    created_at: datetime
    updated_at: datetime


class PublicationCreateRequest(RequestModel):
    product_id: UUID


class SlideCreateRequest(RequestModel):
    content_type: ContentType
    media_id: UUID | None = None
    poster_id: UUID | None = None
    alt_text: str | None = Field(default=None, max_length=ALT_TEXT_MAX)
    caption: str | None = Field(default=None, max_length=CAPTION_MAX)


class SlideUpdateRequest(RequestModel):
    media_id: UUID | None = None
    poster_id: UUID | None = None
    alt_text: str | None = Field(default=None, max_length=ALT_TEXT_MAX)
    caption: str | None = Field(default=None, max_length=CAPTION_MAX)
