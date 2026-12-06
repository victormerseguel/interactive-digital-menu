from datetime import datetime
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import Field, PlainSerializer

from .common import RequestModel, ResponseModel

# Prices are serialized as strings ("12.90") so clients never handle binary floats.
Money = Annotated[Decimal, PlainSerializer(lambda v: f"{v:.2f}", return_type=str, when_used="json")]
PriceInput = Annotated[Decimal, Field(ge=0, le=Decimal("99999999.99"), decimal_places=2, max_digits=10)]


class ProductCategory(ResponseModel):
    id: UUID
    name: str
    is_active: bool


class ProductResponse(ResponseModel):
    id: UUID
    category_id: UUID
    category: ProductCategory | None = None
    name: str
    description: str
    ingredients: str
    allergens: str
    additional_info: str | None
    price: Money
    is_available: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ProductPage(ResponseModel):
    items: list[ProductResponse]
    total: int
    offset: int
    limit: int


class ProductCreateRequest(RequestModel):
    category_id: UUID
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=500)
    ingredients: str = Field(min_length=1, max_length=1000)
    allergens: str = Field(
        min_length=1, max_length=500, description="Declarados pelo gestor; nunca inferidos."
    )
    additional_info: str | None = Field(default=None, max_length=1000)
    price: PriceInput
    is_available: bool = True
    is_active: bool = True


class ProductUpdateRequest(RequestModel):
    category_id: UUID | None = None
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, min_length=1, max_length=500)
    ingredients: str | None = Field(default=None, min_length=1, max_length=1000)
    allergens: str | None = Field(default=None, min_length=1, max_length=500)
    additional_info: str | None = Field(default=None, max_length=1000)
    price: PriceInput | None = None
    is_available: bool | None = None
    is_active: bool | None = None


class AvailabilityRequest(RequestModel):
    is_available: bool
