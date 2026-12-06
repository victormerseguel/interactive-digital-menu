"""RF07 — audiovisual publications and their slides."""

from dataclasses import dataclass
from uuid import UUID

from app.domain.auth import Permission
from app.domain.categories import Category
from app.domain.common import utc_now, validate_full_order
from app.domain.exceptions import ConflictError, DomainValidationError, NotFoundError
from app.domain.media import MediaAsset
from app.domain.products import Product
from app.domain.publications import (
    ContentType,
    Publication,
    Slide,
    ensure_slide_capacity,
    validate_slide_content,
)

from .common import UNSET, Maybe, is_set
from .context import AuthContext
from .ports import UnitOfWork


@dataclass(frozen=True, slots=True)
class PublicationView:
    publication: Publication
    product: Product
    category: Category
    slides: list[Slide]
    media_ids: dict[str, UUID]


def _media_ids(uow: UnitOfWork, ctx: AuthContext, slides: list[Slide]) -> dict[str, UUID]:
    keys = {k for s in slides for k in (s.media_key, s.poster_key) if k}
    return uow.media.ids_for_keys(ctx.restaurant_id, keys)


def _view(
    uow: UnitOfWork, ctx: AuthContext, publication: Publication, slides: list[Slide] | None = None
) -> PublicationView:
    product = uow.products.get(ctx.restaurant_id, publication.product_id)
    category = uow.categories.get(ctx.restaurant_id, product.category_id) if product else None
    if product is None or category is None:  # pragma: no cover - guaranteed by foreign keys
        raise NotFoundError("Produto da publicação não encontrado.")
    if slides is None:
        slides = uow.publications.list_slides(ctx.restaurant_id, publication.id)
    return PublicationView(publication, product, category, slides, _media_ids(uow, ctx, slides))


def _get(uow: UnitOfWork, ctx: AuthContext, publication_id: UUID, *, lock: bool = False) -> Publication:
    repo = uow.publications
    publication = (
        repo.lock(ctx.restaurant_id, publication_id) if lock else repo.get(ctx.restaurant_id, publication_id)
    )
    if publication is None:
        raise NotFoundError("Publicação não encontrada.")
    return publication


def list_publications(uow: UnitOfWork, ctx: AuthContext) -> list[PublicationView]:
    ctx.require(Permission.VIEW_DASHBOARD)
    with uow:
        publications = uow.publications.list(ctx.restaurant_id)
        slides = uow.publications.slides_for(ctx.restaurant_id, [p.id for p in publications])
        categories = {c.id: c for c in uow.categories.list(ctx.restaurant_id)}
        media_ids = _media_ids(uow, ctx, [s for group in slides.values() for s in group])
        views = []
        for publication in publications:
            product = uow.products.get(ctx.restaurant_id, publication.product_id)
            if product is None:  # pragma: no cover
                continue
            views.append(
                PublicationView(
                    publication,
                    product,
                    categories[product.category_id],
                    slides.get(publication.id, []),
                    media_ids,
                )
            )
        return views


def get_publication(uow: UnitOfWork, ctx: AuthContext, publication_id: UUID) -> PublicationView:
    ctx.require(Permission.VIEW_DASHBOARD)
    with uow:
        return _view(uow, ctx, _get(uow, ctx, publication_id))


def create_publication(uow: UnitOfWork, ctx: AuthContext, product_id: UUID) -> PublicationView:
    """Creates an inactive publication with a product information slide (current product data)."""
    ctx.require(Permission.MANAGE_PUBLICATIONS)
    with uow:
        if uow.products.get(ctx.restaurant_id, product_id) is None:
            raise DomainValidationError("Produto não encontrado.", field="product_id")
        if uow.publications.get_for_product(ctx.restaurant_id, product_id) is not None:
            raise ConflictError("Este produto já possui uma publicação.", code="publication_exists")
        publication = Publication.create(
            restaurant_id=ctx.restaurant_id,
            product_id=product_id,
            display_order=uow.publications.next_display_order(ctx.restaurant_id),
        )
        uow.publications.add(publication)
        info = Slide.create(
            restaurant_id=ctx.restaurant_id,
            publication_id=publication.id,
            content=validate_slide_content(
                content_type=ContentType.PRODUCT_INFO, media=None, poster=None, alt_text=None, caption=None
            ),
            display_order=0,
        )
        uow.publications.add_slide(info)
        uow.commit()
        return _view(uow, ctx, publication, [info])


def delete_publication(uow: UnitOfWork, ctx: AuthContext, publication_id: UUID) -> None:
    ctx.require(Permission.DELETE_PUBLICATIONS)
    with uow:
        uow.publications.delete(_get(uow, ctx, publication_id))
        uow.commit()


def reorder_publications(uow: UnitOfWork, ctx: AuthContext, ordered_ids: list[UUID]) -> None:
    ctx.require(Permission.MANAGE_PUBLICATIONS)
    with uow:
        publications = {p.id: p for p in uow.publications.list(ctx.restaurant_id)}
        validate_full_order(ordered_ids, set(publications))
        now = utc_now()
        for position, publication_id in enumerate(ordered_ids):
            publication = publications[publication_id]
            if publication.display_order != position:
                publication.display_order = position
                publication.updated_at = now
                uow.publications.update(publication)
        uow.commit()


def set_publication_active(
    uow: UnitOfWork, ctx: AuthContext, publication_id: UUID, active: bool
) -> PublicationView:
    """Activation requires at least one valid image or video slide."""
    ctx.require(Permission.PUBLISH_PUBLICATIONS)
    with uow:
        publication = _get(uow, ctx, publication_id, lock=True)
        slides = uow.publications.list_slides(ctx.restaurant_id, publication.id)
        if active:
            publication.activate(slides)
        else:
            publication.deactivate()
        uow.publications.update(publication)
        uow.commit()
        return _view(uow, ctx, publication, slides)


# Slides ---------------------------------------------------------------------


def _resolve_media(uow: UnitOfWork, ctx: AuthContext, media_id: UUID | None, field: str) -> MediaAsset | None:
    if media_id is None:
        return None
    asset = uow.media.get(ctx.restaurant_id, media_id)
    if asset is None:
        raise DomainValidationError("Mídia não encontrada.", field=field)
    return asset


def _media_id_for(uow: UnitOfWork, ctx: AuthContext, key: str | None) -> UUID | None:
    if key is None:
        return None
    asset = uow.media.get_by_key(ctx.restaurant_id, key)
    return asset.id if asset else None


@dataclass(frozen=True, slots=True)
class SlideInput:
    content_type: ContentType
    media_id: UUID | None = None
    poster_id: UUID | None = None
    alt_text: str | None = None
    caption: str | None = None


def add_slide(uow: UnitOfWork, ctx: AuthContext, publication_id: UUID, data: SlideInput) -> PublicationView:
    ctx.require(Permission.MANAGE_PUBLICATIONS)
    with uow:
        publication = _get(uow, ctx, publication_id, lock=True)
        slides = uow.publications.list_slides(ctx.restaurant_id, publication.id)
        ensure_slide_capacity(len(slides))
        content = validate_slide_content(
            content_type=data.content_type,
            media=_resolve_media(uow, ctx, data.media_id, "media_id"),
            poster=_resolve_media(uow, ctx, data.poster_id, "poster_id"),
            alt_text=data.alt_text,
            caption=data.caption,
        )
        slide = Slide.create(
            restaurant_id=ctx.restaurant_id,
            publication_id=publication.id,
            content=content,
            display_order=len(slides),
        )
        uow.publications.add_slide(slide)
        uow.commit()
        return _view(uow, ctx, publication, [*slides, slide])


@dataclass(frozen=True, slots=True)
class SlideChanges:
    media_id: Maybe[UUID | None] = UNSET
    poster_id: Maybe[UUID | None] = UNSET
    alt_text: Maybe[str | None] = UNSET
    caption: Maybe[str | None] = UNSET


def update_slide(
    uow: UnitOfWork, ctx: AuthContext, publication_id: UUID, slide_id: UUID, changes: SlideChanges
) -> PublicationView:
    ctx.require(Permission.MANAGE_PUBLICATIONS)
    with uow:
        publication = _get(uow, ctx, publication_id, lock=True)
        slides = uow.publications.list_slides(ctx.restaurant_id, publication.id)
        slide = next((s for s in slides if s.id == slide_id), None)
        if slide is None:
            raise NotFoundError("Tela não encontrada.")
        media_id = changes.media_id if is_set(changes.media_id) else _media_id_for(uow, ctx, slide.media_key)
        poster_id = (
            changes.poster_id if is_set(changes.poster_id) else _media_id_for(uow, ctx, slide.poster_key)
        )
        content = validate_slide_content(
            content_type=slide.content_type,
            media=_resolve_media(uow, ctx, media_id, "media_id"),  # type: ignore[arg-type]
            poster=_resolve_media(uow, ctx, poster_id, "poster_id"),  # type: ignore[arg-type]
            alt_text=changes.alt_text if is_set(changes.alt_text) else slide.alt_text,  # type: ignore[arg-type]
            caption=changes.caption if is_set(changes.caption) else slide.caption,  # type: ignore[arg-type]
        )
        slide.apply_content(content)
        publication.ensure_still_valid(slides)
        uow.publications.update_slide(slide)
        uow.commit()
        return _view(uow, ctx, publication, slides)


def delete_slide(uow: UnitOfWork, ctx: AuthContext, publication_id: UUID, slide_id: UUID) -> PublicationView:
    ctx.require(Permission.DELETE_PUBLICATIONS)
    with uow:
        publication = _get(uow, ctx, publication_id, lock=True)
        slides = uow.publications.list_slides(ctx.restaurant_id, publication.id)
        slide = next((s for s in slides if s.id == slide_id), None)
        if slide is None:
            raise NotFoundError("Tela não encontrada.")
        remaining = [s for s in slides if s.id != slide_id]
        publication.ensure_still_valid(remaining)
        uow.publications.delete_slide(slide)
        _renumber(uow, remaining)
        uow.commit()
        return _view(uow, ctx, publication, remaining)


def reorder_slides(
    uow: UnitOfWork, ctx: AuthContext, publication_id: UUID, ordered_ids: list[UUID]
) -> PublicationView:
    ctx.require(Permission.MANAGE_PUBLICATIONS)
    with uow:
        publication = _get(uow, ctx, publication_id, lock=True)
        slides = {s.id: s for s in uow.publications.list_slides(ctx.restaurant_id, publication.id)}
        validate_full_order(ordered_ids, set(slides))
        ordered = [slides[i] for i in ordered_ids]
        _renumber(uow, ordered)
        uow.commit()
        return _view(uow, ctx, publication, ordered)


def _renumber(uow: UnitOfWork, slides: list[Slide]) -> None:
    """Assigns consecutive positions; the unique constraint is deferred to commit time."""
    now = utc_now()
    for position, slide in enumerate(slides):
        if slide.display_order != position:
            slide.display_order = position
            slide.updated_at = now
            uow.publications.update_slide(slide)
