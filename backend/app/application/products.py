"""RF04, RF05, RF06 — products and availability."""

from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from app.domain.auth import Permission
from app.domain.common import utc_now
from app.domain.exceptions import DomainValidationError, NotFoundError
from app.domain.products import Product, ProductDetails

from .common import UNSET, Maybe, Page, is_set
from .context import AuthContext
from .ports import ProductFilter, UnitOfWork

MAX_PAGE_SIZE = 100


def _get(uow: UnitOfWork, ctx: AuthContext, product_id: UUID) -> Product:
    product = uow.products.get(ctx.restaurant_id, product_id)
    if product is None:
        raise NotFoundError("Produto não encontrado.")
    return product


def _ensure_category(uow: UnitOfWork, ctx: AuthContext, category_id: UUID) -> None:
    # The category must belong to the same restaurant (also enforced by a composite foreign key).
    if uow.categories.get(ctx.restaurant_id, category_id) is None:
        raise DomainValidationError("Categoria não encontrada.", field="category_id")


def list_products(
    uow: UnitOfWork, ctx: AuthContext, filters: ProductFilter, *, offset: int = 0, limit: int = 50
) -> Page[Product]:
    ctx.require(Permission.VIEW_DASHBOARD)
    limit = max(1, min(limit, MAX_PAGE_SIZE))
    offset = max(0, offset)
    with uow:
        items, total = uow.products.list(ctx.restaurant_id, filters, offset=offset, limit=limit)
    return Page(items=items, total=total, offset=offset, limit=limit)


def get_product(uow: UnitOfWork, ctx: AuthContext, product_id: UUID) -> Product:
    ctx.require(Permission.VIEW_DASHBOARD)
    with uow:
        return _get(uow, ctx, product_id)


@dataclass(frozen=True, slots=True)
class ProductInput:
    category_id: UUID
    name: str
    description: str
    ingredients: str
    allergens: str
    additional_info: str | None
    price: Decimal
    is_available: bool = True
    is_active: bool = True


def create_product(uow: UnitOfWork, ctx: AuthContext, data: ProductInput) -> Product:
    ctx.require(Permission.MANAGE_PRODUCTS)
    details = ProductDetails.validated(
        name=data.name,
        description=data.description,
        ingredients=data.ingredients,
        allergens=data.allergens,
        additional_info=data.additional_info,
        price=data.price,
    )
    with uow:
        _ensure_category(uow, ctx, data.category_id)
        product = Product.create(
            restaurant_id=ctx.restaurant_id,
            category_id=data.category_id,
            details=details,
            is_available=data.is_available,
            is_active=data.is_active,
        )
        uow.products.add(product)
        uow.commit()
        return product


@dataclass(frozen=True, slots=True)
class ProductChanges:
    category_id: Maybe[UUID] = UNSET
    name: Maybe[str] = UNSET
    description: Maybe[str] = UNSET
    ingredients: Maybe[str] = UNSET
    allergens: Maybe[str] = UNSET
    additional_info: Maybe[str | None] = UNSET
    price: Maybe[Decimal] = UNSET
    is_available: Maybe[bool] = UNSET
    is_active: Maybe[bool] = UNSET


def update_product(uow: UnitOfWork, ctx: AuthContext, product_id: UUID, changes: ProductChanges) -> Product:
    """RF05: changes are stored once on the product; product_info slides always read the current data."""
    ctx.require(Permission.MANAGE_PRODUCTS)
    with uow:
        product = _get(uow, ctx, product_id)

        def pick(field: str) -> object:
            value = getattr(changes, field)
            return value if is_set(value) else getattr(product, field)

        details = ProductDetails.validated(
            name=pick("name"),  # type: ignore[arg-type]
            description=pick("description"),  # type: ignore[arg-type]
            ingredients=pick("ingredients"),  # type: ignore[arg-type]
            allergens=pick("allergens"),  # type: ignore[arg-type]
            additional_info=pick("additional_info"),  # type: ignore[arg-type]
            price=pick("price"),  # type: ignore[arg-type]
        )
        product.apply_details(details)
        if is_set(changes.category_id) and changes.category_id != product.category_id:
            _ensure_category(uow, ctx, changes.category_id)  # type: ignore[arg-type]
            product.category_id = changes.category_id  # type: ignore[assignment]
        if is_set(changes.is_available):
            product.is_available = bool(changes.is_available)
        if is_set(changes.is_active):
            product.is_active = bool(changes.is_active)
        product.updated_at = utc_now()
        uow.products.update(product)
        uow.commit()
        return product


def set_availability(uow: UnitOfWork, ctx: AuthContext, product_id: UUID, is_available: bool) -> Product:
    """RF06: unavailable products remain visible in the public menu with an explicit warning."""
    ctx.require(Permission.CHANGE_AVAILABILITY)
    with uow:
        product = _get(uow, ctx, product_id)
        product.set_availability(is_available)
        uow.products.update(product)
        uow.commit()
        return product


def delete_product(uow: UnitOfWork, ctx: AuthContext, product_id: UUID) -> None:
    """Deletes the product and, by cascade, its publication and slides (media files are kept)."""
    ctx.require(Permission.MANAGE_PRODUCTS)
    with uow:
        product = _get(uow, ctx, product_id)
        uow.products.delete(product)
        uow.commit()
