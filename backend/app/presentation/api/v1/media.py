from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, File, Query, Response, UploadFile, status
from fastapi.concurrency import run_in_threadpool

from app.application import media as use_cases
from app.domain.exceptions import PayloadTooLargeError
from app.domain.media import MAX_UPLOAD_BYTES, MB
from app.presentation.dependencies import AuthDep, ImagesDep, SettingsDep, StorageDep, UowDep
from app.presentation.mappers import media_response
from app.presentation.schemas.common import ERROR_RESPONSES
from app.presentation.schemas.media import MediaPage, MediaResponse

router = APIRouter(prefix="/media", tags=["Mídias"], responses=ERROR_RESPONSES)


@router.get("", response_model=MediaPage)
def list_media(
    context: AuthDep,
    settings: SettingsDep,
    uow: UowDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> MediaPage:
    """Biblioteca de mídias do estabelecimento (mais recentes primeiro)."""
    page, in_use = use_cases.list_media(uow, context, offset=offset, limit=limit)
    return MediaPage(
        items=[media_response(a, settings, in_use=a.storage_key in in_use) for a in page.items],
        total=page.total,
        offset=page.offset,
        limit=page.limit,
    )


@router.post(
    "",
    response_model=MediaResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        413: {"description": "Arquivo acima do limite"},
        503: {"description": "Armazenamento indisponível"},
    },
)
async def upload_media(
    context: AuthDep,
    settings: SettingsDep,
    uow: UowDep,
    storage: StorageDep,
    images: ImagesDep,
    file: Annotated[
        UploadFile, File(description="Imagem JPEG/PNG/WebP (até 8 MB) ou vídeo MP4/WebM (até 50 MB)")
    ],
) -> MediaResponse:
    """Envia uma mídia. O tipo é identificado pela assinatura binária; SVG e HTML são recusados."""
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise PayloadTooLargeError(f"O arquivo excede o limite de {MAX_UPLOAD_BYTES // MB} MB.")
    asset = await run_in_threadpool(
        use_cases.upload_media, uow, storage, images, context, data=data, original_name=file.filename
    )
    return media_response(asset, settings)


@router.delete("/{media_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_media(media_id: UUID, context: AuthDep, uow: UowDep, storage: StorageDep) -> Response:
    """Exclui uma mídia que não esteja em uso."""
    use_cases.delete_media(uow, storage, context, media_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
