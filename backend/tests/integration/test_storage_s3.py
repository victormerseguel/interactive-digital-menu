"""Exercises the real Boto3 adapter against an S3-compatible endpoint (SeaweedFS in CI).

Skipped when S3_TEST_ENDPOINT is not reachable, unless S3_TEST_REQUIRED=1 (CI), in which
case an unavailable endpoint fails the run instead of silently skipping.
"""

import io
import os
import urllib.error
import urllib.request
import uuid

import pytest

from app.infrastructure.config import Settings
from app.infrastructure.storage import S3MediaStorage

ENDPOINT = os.environ.get("S3_TEST_ENDPOINT")
REQUIRED = os.environ.get("S3_TEST_REQUIRED") == "1"


def _reachable(url: str | None) -> bool:
    if not url:
        return False
    try:
        urllib.request.urlopen(url, timeout=2)  # noqa: S310 - local test endpoint
    except urllib.error.HTTPError:
        return True
    except OSError:
        return False
    return True


AVAILABLE = _reachable(ENDPOINT)
pytestmark = pytest.mark.skipif(not AVAILABLE and not REQUIRED, reason="S3_TEST_ENDPOINT not available")


def anonymous_get(url: str) -> int:
    try:
        with urllib.request.urlopen(url, timeout=5) as response:  # noqa: S310 - local test endpoint
            return response.status
    except urllib.error.HTTPError as error:
        return error.code


@pytest.fixture
def s3_storage() -> S3MediaStorage:
    assert AVAILABLE, f"S3 endpoint {ENDPOINT!r} is required but not reachable"
    settings = Settings(
        s3_endpoint_url=ENDPOINT,
        s3_bucket=f"test-{uuid.uuid4().hex[:12]}",
        s3_access_key_id=os.environ.get("S3_TEST_ACCESS_KEY", ""),
        s3_secret_access_key=os.environ.get("S3_TEST_SECRET_KEY", ""),
    )
    storage = S3MediaStorage(settings)
    storage.ensure_bucket()
    storage.ensure_bucket()  # idempotent
    return storage


def test_put_exists_delete_roundtrip(s3_storage):
    key = f"restaurants/{uuid.uuid4()}/2026/{uuid.uuid4()}.webp"
    s3_storage.put(key, io.BytesIO(b"RIFF....WEBP"), content_type="image/webp", size=12)
    assert s3_storage.exists(key)
    head = s3_storage._client.head_object(Bucket=s3_storage._bucket, Key=key)
    assert head["ContentType"] == "image/webp"
    assert "immutable" in head["CacheControl"]
    s3_storage.delete(key)
    assert not s3_storage.exists(key)


def test_only_media_prefix_is_publicly_readable(s3_storage):
    public_key = f"restaurants/{uuid.uuid4()}.webp"
    private_key = f"internal/{uuid.uuid4()}.txt"
    s3_storage.put(public_key, io.BytesIO(b"img"), content_type="image/webp", size=3)
    s3_storage.put(private_key, io.BytesIO(b"sec"), content_type="text/plain", size=3)
    base = f"{ENDPOINT}/{s3_storage._bucket}"

    assert anonymous_get(f"{base}/{public_key}") == 200
    assert anonymous_get(f"{base}/{private_key}") == 403
    assert anonymous_get(f"{base}/") == 403  # listing is not public


def test_anonymous_writes_are_rejected(s3_storage):
    request = urllib.request.Request(  # noqa: S310 - local test endpoint
        f"{ENDPOINT}/{s3_storage._bucket}/restaurants/evil.html", data=b"<h1>x</h1>", method="PUT"
    )
    with pytest.raises(urllib.error.HTTPError) as error:
        urllib.request.urlopen(request, timeout=5)  # noqa: S310
    assert error.value.code in {401, 403}


def test_delete_of_missing_key_is_tolerated(s3_storage):
    s3_storage.delete("restaurants/does-not-exist.webp")
