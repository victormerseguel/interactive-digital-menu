from datetime import datetime
from uuid import UUID

from pydantic import Field, field_validator

from app.domain.restaurants import validate_color, validate_currency, validate_slug

from .common import RequestModel, ResponseModel, domain_check


class RestaurantResponse(ResponseModel):
    id: UUID
    name: str
    slug: str
    description: str | None
    logo_url: str | None = None
    primary_color: str | None
    accent_color: str | None
    currency: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class RestaurantUpdateRequest(RequestModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    primary_color: str | None = None
    accent_color: str | None = None
    currency: str | None = None
    logo_media_id: UUID | None = Field(
        default=None, description="Imagem da biblioteca de mídias; null remove o logotipo."
    )
    slug: str | None = Field(default=None, description="Somente o proprietário pode alterar.")
    is_active: bool | None = Field(default=None, description="Somente o proprietário pode alterar.")

    @field_validator("slug")
    @classmethod
    def _slug(cls, value: str | None) -> str | None:
        return None if value is None else domain_check(validate_slug, value)

    @field_validator("primary_color", "accent_color")
    @classmethod
    def _color(cls, value: str | None) -> str | None:
        return domain_check(validate_color, value, field="color")

    @field_validator("currency")
    @classmethod
    def _currency(cls, value: str | None) -> str | None:
        return None if value is None else domain_check(validate_currency, value)


class DashboardStatsResponse(ResponseModel):
    categories: int
    active_categories: int
    products: int
    active_products: int
    unavailable_products: int
    publications: int
    active_publications: int
