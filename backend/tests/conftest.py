"""Test configuration.

Integration tests run against a real PostgreSQL database given by TEST_DATABASE_URL
(created by docker compose as ``menu_test``). The schema is rebuilt with Alembic once
per session and tables are truncated between tests.
"""

import os

os.environ.setdefault("TEST_DATABASE_URL", "postgresql+psycopg://menu:menu@localhost:5433/menu_test")
os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]
os.environ["APP_ENV"] = "test"
os.environ["JWT_SECRET"] = "test-secret-key-with-at-least-thirty-two-characters"
os.environ["ALLOWED_ORIGINS"] = "http://localhost:3000"
os.environ["TRUSTED_PROXY_COUNT"] = "1"
os.environ.setdefault("S3_BUCKET", "menu-media-test")
os.environ.setdefault("S3_AUTO_CREATE_BUCKET", "true")
os.environ.setdefault("S3_ACCESS_KEY_ID", "menu-dev-access")
os.environ.setdefault("S3_SECRET_ACCESS_KEY", "menu-dev-secret-key")
os.environ.setdefault("MEDIA_PUBLIC_BASE_URL", "http://localhost:9000/menu-media-test")
