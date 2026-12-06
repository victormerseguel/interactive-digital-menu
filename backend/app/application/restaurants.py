"""Use cases for the authenticated restaurant."""

from dataclasses import dataclass
from uuid import UUID

from app.domain.auth import Permission
from app.domain.common import utc_now
from app.domain.exceptions import ConflictError, DomainValidationError, NotFoundError
from app.domain.media import MediaKind
from app.domain.restaurants import (
    Restaurant,
    validate_color,
    validate_currency,
    validate_description,
    validate_name,
    validate_slug,
)

from .common import UNSET, Maybe, is_set
from .context import AuthContext
from .ports import DashboardStats, UnitOfWork


def get_restaurant(uow: UnitOfWork, ctx: AuthContext) -> Restaurant:
    ctx.require(Permission.VIEW_DASHBOARD)
    with uow:
        restaurant = uow.restaurants.get(ctx.restaurant_id)
    if restaurant is None:  # pragma: no cover - guaranteed by foreign key
        raise NotFoundError("Estabelecimento não encontrado.")
    return restaurant


@dataclass(frozen=True, slots=True)
class RestaurantChanges:
    name: Maybe[str] = UNSET
    description: Maybe[str | None] = UNSET
    primary_color: Maybe[str | None] = UNSET
    accent_color: Maybe[str | None] = UNSET
    currency: Maybe[str] = UNSET
    logo_media_id: Maybe[UUID | None] = UNSET
    slug: Maybe[str] = UNSET
    is_active: Maybe[bool] = UNSET


def update_restaurant(uow: UnitOfWork, ctx: AuthContext, changes: RestaurantChanges) -> Restaurant:
    ctx.require(Permission.EDIT_RESTAURANT)
    if is_set(changes.slug) or is_set(changes.is_active):
        ctx.require(Permission.ADMINISTER_RESTAURANT)

    with uow:
        restaurant = uow.restaurants.get(ctx.restaurant_id)
        if restaurant is None:  # pragma: no cover
            raise NotFoundError("Estabelecimento não encontrado.")

        if is_set(changes.name):
            restaurant.name = validate_name(changes.name)  # type: ignore[arg-type]
        if is_set(changes.description):
            restaurant.description = validate_description(changes.description)  # type: ignore[arg-type]
        if is_set(changes.primary_color):
            restaurant.primary_color = validate_color(changes.primary_color, field="primary_color")  # type: ignore[arg-type]
        if is_set(changes.accent_color):
            restaurant.accent_color = validate_color(changes.accent_color, field="accent_color")  # type: ignore[arg-type]
        if is_set(changes.currency):
            restaurant.currency = validate_currency(changes.currency)  # type: ignore[arg-type]
        if is_set(changes.logo_media_id):
            restaurant.logo_key = _resolve_logo(uow, ctx, changes.logo_media_id)  # type: ignore[arg-type]
        if is_set(changes.slug):
            slug = validate_slug(changes.slug)  # type: ignore[arg-type]
            if slug != restaurant.slug and uow.restaurants.slug_exists(slug):
                raise ConflictError("Este endereço já está em uso. Escolha outro.", code="slug_taken")
            restaurant.slug = slug
        if is_set(changes.is_active):
            restaurant.is_active = bool(changes.is_active)

        restaurant.updated_at = utc_now()
        uow.restaurants.update(restaurant)
        uow.commit()
        return restaurant


def get_stats(uow: UnitOfWork, ctx: AuthContext) -> DashboardStats:
    ctx.require(Permission.VIEW_DASHBOARD)
    with uow:
        return uow.restaurants.stats(ctx.restaurant_id)


def _resolve_logo(uow: UnitOfWork, ctx: AuthContext, media_id: UUID | None) -> str | None:
    if media_id is None:
        return None
    asset = uow.media.get(ctx.restaurant_id, media_id)
    if asset is None:
        raise DomainValidationError("Mídia não encontrada.", field="logo_media_id")
    if asset.kind is not MediaKind.IMAGE:
        raise DomainValidationError("O logotipo deve ser uma imagem.", field="logo_media_id")
    return asset.storage_key
