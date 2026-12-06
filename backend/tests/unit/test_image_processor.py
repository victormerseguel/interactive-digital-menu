import io

import pytest
from PIL import Image

from app.domain.exceptions import DomainValidationError
from app.infrastructure.images import PillowImageProcessor


def encode(image: Image.Image, fmt: str, **kwargs) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format=fmt, **kwargs)
    return buffer.getvalue()


def test_resizes_large_images_keeping_aspect_ratio():
    result = PillowImageProcessor().process(encode(Image.new("RGB", (4000, 2000)), "PNG"))
    assert (result.width, result.height) == (1600, 800)
    assert result.mime_type == "image/webp"
    assert Image.open(io.BytesIO(result.data)).format == "WEBP"


def test_keeps_small_images_size_and_transparency():
    result = PillowImageProcessor().process(encode(Image.new("RGBA", (40, 30), (0, 0, 0, 0)), "PNG"))
    assert (result.width, result.height) == (40, 30)
    assert Image.open(io.BytesIO(result.data)).mode == "RGBA"


def test_applies_exif_orientation_and_strips_metadata():
    exif = Image.Exif()
    exif[0x0112] = 6  # rotate 90° clockwise
    exif[0x010F] = "SecretCamera"
    data = encode(Image.new("RGB", (200, 100)), "JPEG", exif=exif.tobytes())
    result = PillowImageProcessor().process(data)
    assert (result.width, result.height) == (100, 200)
    assert b"SecretCamera" not in result.data
    assert not Image.open(io.BytesIO(result.data)).getexif()


def test_converts_palette_images():
    result = PillowImageProcessor().process(encode(Image.new("P", (10, 10)), "PNG"))
    assert result.width == 10


@pytest.mark.parametrize("data", [b"\x89PNG\r\n\x1a\n" + b"x" * 50, b"not an image"])
def test_rejects_unreadable_images(data):
    with pytest.raises(DomainValidationError):
        PillowImageProcessor().process(data)


def test_rejects_decompression_bombs(monkeypatch):
    monkeypatch.setattr(Image, "MAX_IMAGE_PIXELS", 1000)
    with pytest.raises(DomainValidationError):
        PillowImageProcessor().process(encode(Image.new("RGB", (100, 100)), "PNG"))
