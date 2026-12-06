"""Media library: validated uploads to object storage and safe deletion."""

import io
import logging
from uuid import UUID

from app.domain.auth import Permission
from app.domain.exceptions import (
    BusinessRuleError,
    DomainValidationError,
    NotFoundError,
    PayloadTooLargeError,
)
from app.domain.media import MB, MediaAsset, MediaKind, detect_media, max_bytes_for

from .common import Page
from .context import AuthContext
from .ports import ImageProcessor, MediaStorage, UnitOfWork

logger = logging.getLogger(__name__)
MAX_PAGE_SIZE = 100


def upload_media(
    uow: UnitOfWork,
    storage: MediaStorage,
    images: ImageProcessor,
    ctx: AuthContext,
    *,
    data: bytes,
    original_name: str | None,
) -> MediaAsset:
    """Stores an image or video after validating its binary signature and size.

    Images are re-encoded (WebP, max 1600 px, without metadata). The database row is only
    created after a successful upload; if the database write fails, the object is removed.
    """
    ctx.require(Permission.UPLOAD_MEDIA)
    detected = detect_media(data[:64])
    if detected is None:
        raise DomainValidationError(
            "Formato não suportado. Envie imagens JPEG, PNG ou WebP, ou vídeos MP4 ou WebM.", field="file"
        )
    limit = max_bytes_for(detected.kind)
    if len(data) > limit:
        raise PayloadTooLargeError(f"O arquivo excede o limite de {limit // MB} MB para este tipo de mídia.")

    width = height = None
    payload, mime_type, extension = data, detected.mime_type, detected.extension
    if detected.kind is MediaKind.IMAGE:
        processed = images.process(data)
        payload, mime_type, extension = processed.data, processed.mime_type, processed.extension
        width, height = processed.width, processed.height

    asset = MediaAsset.create(
        restaurant_id=ctx.restaurant_id,
        kind=detected.kind,
        mime_type=mime_type,
        extension=extension,
        size_bytes=len(payload),
        width=width,
        height=height,
        original_name=original_name,
    )
    storage.put(asset.storage_key, io.BytesIO(payload), content_type=mime_type, size=len(payload))
    try:
        with uow:
            uow.media.add(asset)
            uow.commit()
    except Exception:
        storage.delete(asset.storage_key)
        raise
    return asset


def list_media(
    uow: UnitOfWork, ctx: AuthContext, *, offset: int = 0, limit: int = 50
) -> tuple[Page[MediaAsset], set[str]]:
    ctx.require(Permission.VIEW_DASHBOARD)
    limit = max(1, min(limit, MAX_PAGE_SIZE))
    with uow:
        items, total = uow.media.list(ctx.restaurant_id, offset=max(0, offset), limit=limit)
        in_use = uow.media.keys_in_use(ctx.restaurant_id)
    return Page(items=items, total=total, offset=offset, limit=limit), in_use


def get_media(uow: UnitOfWork, ctx: AuthContext, media_id: UUID) -> MediaAsset:
    ctx.require(Permission.VIEW_DASHBOARD)
    with uow:
        asset = uow.media.get(ctx.restaurant_id, media_id)
    if asset is None:
        raise NotFoundError("Mídia não encontrada.")
    return asset


def delete_media(uow: UnitOfWork, storage: MediaStorage, ctx: AuthContext, media_id: UUID) -> None:
    """Deletes media that is not referenced by any slide or logo; the object is removed after commit."""
    ctx.require(Permission.DELETE_MEDIA)
    with uow:
        asset = uow.media.get(ctx.restaurant_id, media_id)
        if asset is None:
            raise NotFoundError("Mídia não encontrada.")
        if uow.media.is_in_use(ctx.restaurant_id, asset.storage_key):
            raise BusinessRuleError(
                "Esta mídia está em uso em uma publicação ou como logotipo e não pode ser excluída.",
                code="media_in_use",
            )
        uow.media.delete(asset)
        uow.commit()
    storage.delete(asset.storage_key)
