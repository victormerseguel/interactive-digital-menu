from datetime import datetime
from uuid import UUID

from pydantic import Field

from .common import RequestModel, ResponseModel


class CategoryResponse(ResponseModel):
    id: UUID
    name: str
    description: str | None
    display_order: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class CategoryCreateRequest(RequestModel):
    name: str = Field(min_length=1, max_length=80)
    description: str | None = Field(default=None, max_length=500)
    is_active: bool = True


class CategoryUpdateRequest(RequestModel):
    name: str | None = Field(default=None, min_length=1, max_length=80)
    description: str | None = Field(default=None, max_length=500)
    is_active: bool | None = None


class OrderRequest(RequestModel):
    ids: list[UUID] = Field(min_length=1, max_length=500, description="Todos os itens, na nova ordem.")
