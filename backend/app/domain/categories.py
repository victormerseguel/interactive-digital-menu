"""Product categories."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from .common import new_id, optional_text, require_text, utc_now


def validate_category_name(name: str) -> str:
    return require_text(name, field="name", label="Nome da categoria", max_length=80)


def validate_category_description(description: str | None) -> str | None:
    return optional_text(description, field="description", label="Descrição", max_length=500)


@dataclass(slots=True)
class Category:
    id: UUID
    restaurant_id: UUID
    name: str
    description: str | None
    display_order: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    @classmethod
    def create(
        cls,
        *,
        restaurant_id: UUID,
        name: str,
        description: str | None,
        display_order: int,
        is_active: bool = True,
    ) -> "Category":
        now = utc_now()
        return cls(
            id=new_id(),
            restaurant_id=restaurant_id,
            name=validate_category_name(name),
            description=validate_category_description(description),
            display_order=display_order,
            is_active=is_active,
            created_at=now,
            updated_at=now,
        )
