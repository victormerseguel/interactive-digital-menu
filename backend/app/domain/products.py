"""Products and price rules."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from uuid import UUID

from .common import new_id, optional_text, require_text, utc_now
from .exceptions import DomainValidationError

MAX_PRICE = Decimal("99999999.99")  # NUMERIC(10,2)
_CENT = Decimal("0.01")


def validate_price(price: Decimal | str | int) -> Decimal:
    if isinstance(price, float):  # pragma: no cover - guarded by type hints, kept as a safety net
        raise DomainValidationError("Preço deve ser decimal, não ponto flutuante.", field="price")
    try:
        value = Decimal(str(price))
    except (InvalidOperation, ValueError):
        raise DomainValidationError("Informe um preço válido.", field="price") from None
    if not value.is_finite():
        raise DomainValidationError("Informe um preço válido.", field="price")
    if value < 0:
        raise DomainValidationError("O preço deve ser maior ou igual a zero.", field="price")
    if value > MAX_PRICE:
        raise DomainValidationError("O preço excede o valor máximo permitido.", field="price")
    if value != value.quantize(_CENT):
        raise DomainValidationError("O preço deve ter no máximo duas casas decimais.", field="price")
    return value.quantize(_CENT)


@dataclass(slots=True)
class ProductDetails:
    """Descriptive fields shared by create and update operations."""

    name: str
    description: str
    ingredients: str
    allergens: str
    additional_info: str | None
    price: Decimal

    @classmethod
    def validated(
        cls,
        *,
        name: str,
        description: str,
        ingredients: str,
        allergens: str,
        additional_info: str | None,
        price: Decimal | str,
    ) -> "ProductDetails":
        return cls(
            name=require_text(name, field="name", label="Nome do produto", max_length=120),
            description=require_text(description, field="description", label="Descrição", max_length=500),
            ingredients=require_text(ingredients, field="ingredients", label="Ingredientes", max_length=1000),
            # Allergens are always declared by the manager and never inferred.
            allergens=require_text(allergens, field="allergens", label="Alergênicos", max_length=500),
            additional_info=optional_text(
                additional_info, field="additional_info", label="Informações adicionais", max_length=1000
            ),
            price=validate_price(price),
        )


@dataclass(slots=True)
class Product:
    id: UUID
    restaurant_id: UUID
    category_id: UUID
    name: str
    description: str
    ingredients: str
    allergens: str
    additional_info: str | None
    price: Decimal
    is_available: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime

    @classmethod
    def create(
        cls,
        *,
        restaurant_id: UUID,
        category_id: UUID,
        details: ProductDetails,
        is_available: bool = True,
        is_active: bool = True,
    ) -> "Product":
        now = utc_now()
        return cls(
            id=new_id(),
            restaurant_id=restaurant_id,
            category_id=category_id,
            name=details.name,
            description=details.description,
            ingredients=details.ingredients,
            allergens=details.allergens,
            additional_info=details.additional_info,
            price=details.price,
            is_available=is_available,
            is_active=is_active,
            created_at=now,
            updated_at=now,
        )

    def apply_details(self, details: ProductDetails) -> None:
        self.name = details.name
        self.description = details.description
        self.ingredients = details.ingredients
        self.allergens = details.allergens
        self.additional_info = details.additional_info
        self.price = details.price
        self.updated_at = utc_now()

    def set_availability(self, is_available: bool) -> None:
        self.is_available = is_available
        self.updated_at = utc_now()
