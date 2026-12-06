from datetime import datetime
from uuid import UUID

from app.domain.media import MediaKind

from .common import ResponseModel


class MediaResponse(ResponseModel):
    id: UUID
    url: str
    kind: MediaKind
    mime_type: str
    size_bytes: int
    width: int | None
    height: int | None
    original_name: str | None
    in_use: bool = False
    created_at: datetime


class MediaPage(ResponseModel):
    items: list[MediaResponse]
    total: int
    offset: int
    limit: int
