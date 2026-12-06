"""S3-compatible media storage (SeaweedFS in development, any S3 provider in production)."""

import json
import logging
from typing import BinaryIO

import boto3
from botocore.client import Config
from botocore.exceptions import BotoCoreError, ClientError

from app.domain.exceptions import ServiceUnavailableError
from app.infrastructure.config import Settings

logger = logging.getLogger(__name__)
PUBLIC_PREFIX = "restaurants/"


class S3MediaStorage:
    def __init__(self, settings: Settings):
        self._bucket = settings.s3_bucket
        self._client = boto3.client(
            "s3",
            endpoint_url=settings.s3_endpoint_url or None,
            region_name=settings.s3_region,
            aws_access_key_id=settings.s3_access_key_id.get_secret_value() or None,
            aws_secret_access_key=settings.s3_secret_access_key.get_secret_value() or None,
            config=Config(
                signature_version="s3v4", s3={"addressing_style": "path"}, retries={"max_attempts": 3}
            ),
        )

    def ensure_bucket(self) -> None:
        """Development/test helper: creates the bucket with public read restricted to media keys."""
        try:
            self._client.head_bucket(Bucket=self._bucket)
        except ClientError:
            self._client.create_bucket(Bucket=self._bucket)
        policy = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Principal": {"AWS": ["*"]},
                    "Action": ["s3:GetObject"],
                    "Resource": [f"arn:aws:s3:::{self._bucket}/{PUBLIC_PREFIX}*"],
                }
            ],
        }
        self._client.put_bucket_policy(Bucket=self._bucket, Policy=json.dumps(policy))

    def put(self, key: str, data: BinaryIO, *, content_type: str, size: int) -> None:
        try:
            self._client.put_object(
                Bucket=self._bucket,
                Key=key,
                Body=data,
                ContentType=content_type,
                ContentLength=size,
                CacheControl="public, max-age=31536000, immutable",
            )
        except (BotoCoreError, ClientError) as exc:
            logger.error("Media upload failed for key %s: %s", key, type(exc).__name__)
            raise ServiceUnavailableError(
                "Não foi possível armazenar o arquivo. Tente novamente em instantes."
            ) from exc

    def delete(self, key: str) -> None:
        try:
            self._client.delete_object(Bucket=self._bucket, Key=key)
        except (BotoCoreError, ClientError) as exc:  # orphan objects are tolerated and logged
            logger.warning("Could not delete media object %s: %s", key, type(exc).__name__)

    def exists(self, key: str) -> bool:
        try:
            self._client.head_object(Bucket=self._bucket, Key=key)
            return True
        except ClientError:
            return False
