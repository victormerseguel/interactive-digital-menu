"""Media assets and file signature rules."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from .common import new_id, utc_now


class MediaKind(StrEnum):
    IMAGE = "image"
    VIDEO = "video"


MB = 1024 * 1024
MAX_IMAGE_BYTES = 8 * MB
MAX_VIDEO_BYTES = 50 * MB
MAX_UPLOAD_BYTES = max(MAX_IMAGE_BYTES, MAX_VIDEO_BYTES)
MAX_IMAGE_SIDE = 1600
MAX_IMAGE_PIXELS = 40_000_000  # decompression bomb guard

# ISO base media brands accepted as MP4 video. HEIF/AVIF brands are images and QuickTime
# ("qt  ") is not reliably playable outside Safari, so both are rejected.
_MP4_BRANDS = frozenset(
    {
        b"isom",
        b"iso2",
        b"iso4",
        b"iso5",
        b"iso6",
        b"mp41",
        b"mp42",
        b"avc1",
        b"M4V ",
        b"M4VP",
        b"dash",
        b"msnv",
    }
)


@dataclass(frozen=True, slots=True)
class DetectedMedia:
    kind: MediaKind
    mime_type: str
    extension: str


def detect_media(head: bytes) -> DetectedMedia | None:
    """Identifies an allowed media type from the first bytes of a file.

    Only the binary signature is trusted; file names and client content types are ignored.
    SVG, HTML and any other formats return ``None``.
    """
    if head.startswith(b"\xff\xd8\xff"):
        return DetectedMedia(MediaKind.IMAGE, "image/jpeg", "jpg")
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return DetectedMedia(MediaKind.IMAGE, "image/png", "png")
    if len(head) >= 12 and head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return DetectedMedia(MediaKind.IMAGE, "image/webp", "webp")
    if len(head) >= 12 and head[4:8] == b"ftyp" and head[8:12] in _MP4_BRANDS:
        return DetectedMedia(MediaKind.VIDEO, "video/mp4", "mp4")
    if head.startswith(b"\x1a\x45\xdf\xa3") and b"webm" in head[:64]:
        return DetectedMedia(MediaKind.VIDEO, "video/webm", "webm")
    return None


def max_bytes_for(kind: MediaKind) -> int:
    return MAX_IMAGE_BYTES if kind is MediaKind.IMAGE else MAX_VIDEO_BYTES


def build_storage_key(restaurant_id: UUID, asset_id: UUID, extension: str, now: datetime) -> str:
    return f"restaurants/{restaurant_id}/{now:%Y}/{asset_id}.{extension}"


@dataclass(slots=True)
class MediaAsset:
    id: UUID
    restaurant_id: UUID
    storage_key: str
    kind: MediaKind
    mime_type: str
    size_bytes: int
    width: int | None
    height: int | None
    original_name: str | None
    created_at: datetime

    @classmethod
    def create(
        cls,
        *,
        restaurant_id: UUID,
        kind: MediaKind,
        mime_type: str,
        extension: str,
        size_bytes: int,
        width: int | None,
        height: int | None,
        original_name: str | None,
    ) -> "MediaAsset":
        now = utc_now()
        asset_id = new_id()
        name = (original_name or "").strip()[:200] or None
        return cls(
            id=asset_id,
            restaurant_id=restaurant_id,
            storage_key=build_storage_key(restaurant_id, asset_id, extension, now),
            kind=kind,
            mime_type=mime_type,
            size_bytes=size_bytes,
            width=width,
            height=height,
            original_name=name,
            created_at=now,
        )
