"""Exercises the real Boto3 adapter against an S3-compatible endpoint (MinIO in CI).

Skipped when S3_TEST_ENDPOINT is not set or not reachable.
"""

import io
import json
import os
import urllib.request
import uuid

import pytest

from app.infrastructure.config import Settings
from app.infrastructure.storage import S3MediaStorage

ENDPOINT = os.environ.get("S3_TEST_ENDPOINT")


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


pytestmark = pytest.mark.skipif(not _reachable(ENDPOINT), reason="S3_TEST_ENDPOINT not available")


@pytest.fixture
def s3_storage() -> S3MediaStorage:
    settings = Settings(
        s3_endpoint_url=ENDPOINT,
        s3_bucket=f"test-{uuid.uuid4().hex[:12]}",
        s3_access_key_id=os.environ.get("S3_TEST_ACCESS_KEY", "minioadmin"),
        s3_secret_access_key=os.environ.get("S3_TEST_SECRET_KEY", "minioadmin"),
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


def test_bucket_policy_only_exposes_media_prefix(s3_storage):
    policy = json.loads(s3_storage._client.get_bucket_policy(Bucket=s3_storage._bucket)["Policy"])
    statement = policy["Statement"][0]
    assert statement["Action"] == ["s3:GetObject"]
    assert statement["Resource"] == [f"arn:aws:s3:::{s3_storage._bucket}/restaurants/*"]


def test_delete_of_missing_key_is_tolerated(s3_storage):
    s3_storage.delete("restaurants/does-not-exist.webp")
