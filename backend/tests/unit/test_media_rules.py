import uuid
from datetime import UTC, datetime

import pytest

from app.domain.media import (
    MAX_IMAGE_BYTES,
    MAX_VIDEO_BYTES,
    MediaKind,
    build_storage_key,
    detect_media,
    max_bytes_for,
)


@pytest.mark.parametrize(
    ("head", "mime"),
    [
        (b"\xff\xd8\xff\xe0" + b"\x00" * 20, "image/jpeg"),
        (b"\x89PNG\r\n\x1a\n" + b"\x00" * 20, "image/png"),
        (b"RIFF\x00\x00\x00\x00WEBPVP8 ", "image/webp"),
        (b"\x00\x00\x00\x20ftypisom\x00\x00\x02\x00", "video/mp4"),
        (b"\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00", "video/mp4"),
        (b"\x1a\x45\xdf\xa3\x9f\x42\x86\x81\x01\x42\x82\x84webm", "video/webm"),
    ],
)
def test_detects_allowed_signatures(head, mime):
    detected = detect_media(head)
    assert detected is not None
    assert detected.mime_type == mime


@pytest.mark.parametrize(
    "head",
    [
        b'<?xml version="1.0"?><svg xmlns="http://www.w3.org/2000/svg">',
        b"<svg onload=alert(1)>",
        b"<!DOCTYPE html><html>",
        b"GIF89a\x01\x00",
        b"%PDF-1.7",
        b"\x00\x00\x00\x18ftypheic\x00\x00\x00\x00",  # HEIF image disguised as ISO media
        b"\x00\x00\x00\x14ftypqt  \x00\x00\x00\x00",  # QuickTime
        b"\x1a\x45\xdf\xa3\x9f\x42\x86\x81\x01matroska",  # MKV without webm doctype
        b"",
    ],
)
def test_rejects_other_formats(head):
    assert detect_media(head) is None


def test_size_limits():
    assert max_bytes_for(MediaKind.IMAGE) == MAX_IMAGE_BYTES == 8 * 1024 * 1024
    assert max_bytes_for(MediaKind.VIDEO) == MAX_VIDEO_BYTES == 50 * 1024 * 1024


def test_storage_key_is_scoped_by_restaurant():
    rid, aid = uuid.uuid4(), uuid.uuid4()
    key = build_storage_key(rid, aid, "webp", datetime(2026, 12, 6, tzinfo=UTC))
    assert key == f"restaurants/{rid}/2026/{aid}.webp"
