"""RF03 — category management for the authenticated restaurant."""

from dataclasses import dataclass
from uuid import UUID

from app.domain.auth import Permission
from app.domain.categories import Category, validate_category_description, validate_category_name
from app.domain.common import utc_now, validate_full_order
from app.domain.exceptions import BusinessRuleError, ConflictError, NotFoundError

from .common import UNSET, Maybe, is_set
from .context import AuthContext
from .ports import UnitOfWork

NAME_CONFLICT = "Já existe uma categoria com este nome."


def _get(uow: UnitOfWork, ctx: AuthContext, category_id: UUID) -> Category:
    category = uow.categories.get(ctx.restaurant_id, category_id)
    if category is None:
        raise NotFoundError("Categoria não encontrada.")
    return category


def list_categories(uow: UnitOfWork, ctx: AuthContext) -> list[Category]:
    ctx.require(Permission.VIEW_DASHBOARD)
    with uow:
        return uow.categories.list(ctx.restaurant_id)


def get_category(uow: UnitOfWork, ctx: AuthContext, category_id: UUID) -> Category:
    ctx.require(Permission.VIEW_DASHBOARD)
    with uow:
        return _get(uow, ctx, category_id)


def create_category(
    uow: UnitOfWork, ctx: AuthContext, *, name: str, description: str | None, is_active: bool = True
) -> Category:
    ctx.require(Permission.MANAGE_CATEGORIES)
    with uow:
        order = uow.categories.next_display_order(ctx.restaurant_id)
        category = Category.create(
            restaurant_id=ctx.restaurant_id,
            name=name,
            description=description,
            display_order=order,
            is_active=is_active,
        )
        if uow.categories.name_exists(ctx.restaurant_id, category.name):
            raise ConflictError(NAME_CONFLICT, code="category_name_conflict")
        uow.categories.add(category)
        uow.commit()
        return category


@dataclass(frozen=True, slots=True)
class CategoryChanges:
    name: Maybe[str] = UNSET
    description: Maybe[str | None] = UNSET
    is_active: Maybe[bool] = UNSET


def update_category(
    uow: UnitOfWork, ctx: AuthContext, category_id: UUID, changes: CategoryChanges
) -> Category:
    ctx.require(Permission.MANAGE_CATEGORIES)
    with uow:
        category = _get(uow, ctx, category_id)
        if is_set(changes.name):
            name = validate_category_name(changes.name)  # type: ignore[arg-type]
            if uow.categories.name_exists(ctx.restaurant_id, name, exclude_id=category.id):
                raise ConflictError(NAME_CONFLICT, code="category_name_conflict")
            category.name = name
        if is_set(changes.description):
            category.description = validate_category_description(changes.description)  # type: ignore[arg-type]
        if is_set(changes.is_active):
            category.is_active = bool(changes.is_active)
        category.updated_at = utc_now()
        uow.categories.update(category)
        uow.commit()
        return category


def reorder_categories(uow: UnitOfWork, ctx: AuthContext, ordered_ids: list[UUID]) -> list[Category]:
    ctx.require(Permission.MANAGE_CATEGORIES)
    with uow:
        categories = {c.id: c for c in uow.categories.list(ctx.restaurant_id)}
        validate_full_order(ordered_ids, set(categories))
        now = utc_now()
        for position, category_id in enumerate(ordered_ids):
            category = categories[category_id]
            if category.display_order != position:
                category.display_order = position
                category.updated_at = now
                uow.categories.update(category)
        uow.commit()
        return [categories[i] for i in ordered_ids]


def delete_category(uow: UnitOfWork, ctx: AuthContext, category_id: UUID) -> None:
    ctx.require(Permission.MANAGE_CATEGORIES)
    with uow:
        category = _get(uow, ctx, category_id)
        if uow.categories.count_products(ctx.restaurant_id, category.id) > 0:
            raise BusinessRuleError(
                "Esta categoria possui produtos. Mova ou exclua os produtos antes de excluí-la, "
                "ou apenas desative a categoria.",
                code="category_has_products",
            )
        uow.categories.delete(category)
        uow.commit()
