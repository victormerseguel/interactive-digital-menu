import itertools
import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from app.infrastructure.config import get_settings
from app.infrastructure.orm import Base

BACKEND_DIR = Path(__file__).resolve().parents[2]
DEFAULT_PASSWORD = "uma-senha-bem-segura-123"
_counter = itertools.count(1)


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        if "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)


@pytest.fixture(scope="session")
def database_url() -> str:
    return os.environ["TEST_DATABASE_URL"]


@pytest.fixture(scope="session")
def migrated_database(database_url: str) -> str:
    engine = create_engine(database_url)
    with engine.begin() as conn:
        conn.execute(text("DROP SCHEMA IF EXISTS public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))
    engine.dispose()
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.attributes["database_url"] = database_url
    command.upgrade(config, "head")
    return database_url


@pytest.fixture
def db_engine(migrated_database: str):
    engine = create_engine(migrated_database)
    yield engine
    tables = ", ".join(t.name for t in reversed(Base.metadata.sorted_tables))
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))
    engine.dispose()


@pytest.fixture
def client(db_engine) -> Iterator[TestClient]:
    get_settings.cache_clear()
    from app.main import create_app

    with TestClient(create_app(), base_url="http://testserver") as test_client:
        yield test_client


def unique(prefix: str) -> str:
    return f"{prefix}{next(_counter)}{os.getpid()}"


class AdminClient:
    """Wraps a TestClient session for one authenticated user (cookies + CSRF header)."""

    def __init__(self, client: TestClient, session: dict):
        self.http = client
        self.session = session
        self.csrf = client.cookies.get(get_settings().csrf_cookie_name)
        self.cookies = dict(client.cookies)

    @property
    def restaurant_id(self) -> str:
        return self.session["restaurant"]["id"]

    def request(self, method: str, url: str, **kwargs):
        headers = kwargs.pop("headers", {})
        if method.upper() not in {"GET", "HEAD", "OPTIONS"}:
            headers.setdefault("X-CSRF-Token", self.csrf)
        self.http.cookies.clear()
        for name, value in self.cookies.items():
            self.http.cookies.set(name, value)
        return self.http.request(method, url, headers=headers, **kwargs)

    def get(self, url: str, **kwargs):
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs):
        return self.request("POST", url, **kwargs)

    def patch(self, url: str, **kwargs):
        return self.request("PATCH", url, **kwargs)

    def put(self, url: str, **kwargs):
        return self.request("PUT", url, **kwargs)

    def delete(self, url: str, **kwargs):
        return self.request("DELETE", url, **kwargs)


def register(
    client: TestClient, *, slug: str | None = None, email: str | None = None, name: str = "Restaurante"
):
    slug = slug or unique("rest-")
    email = email or f"{unique('owner')}@example.com"
    client.cookies.clear()
    return client.post(
        "/api/v1/auth/register",
        json={
            "restaurant": {"name": name, "slug": slug},
            "owner": {"name": "Proprietária", "email": email, "password": DEFAULT_PASSWORD},
        },
    )


def login_as(client: TestClient, email: str, password: str = DEFAULT_PASSWORD, ip: str = "203.0.113.10"):
    client.cookies.clear()
    return client.post(
        "/api/v1/auth/login", json={"email": email, "password": password}, headers={"X-Forwarded-For": ip}
    )


@pytest.fixture
def owner_factory(client: TestClient):
    def factory(**kwargs) -> AdminClient:
        response = register(client, **kwargs)
        assert response.status_code == 201, response.text
        return AdminClient(client, response.json())

    return factory


@pytest.fixture
def owner(owner_factory) -> AdminClient:
    return owner_factory(name="Restaurante A")


@pytest.fixture
def other_owner(owner_factory) -> AdminClient:
    return owner_factory(name="Restaurante B")


@pytest.fixture
def member_factory(client: TestClient):
    """Creates a manager or editor in the owner's restaurant and returns a logged-in client."""

    def factory(owner: AdminClient, role: str) -> AdminClient:
        email = f"{unique(role)}@example.com"
        created = owner.post(
            "/api/v1/users",
            json={"name": role.title(), "email": email, "password": DEFAULT_PASSWORD, "role": role},
        )
        assert created.status_code == 201, created.text
        response = login_as(client, email)
        assert response.status_code == 200, response.text
        return AdminClient(client, response.json())

    return factory


def create_category(admin: AdminClient, name: str = "Burgers", **extra) -> dict:
    response = admin.post("/api/v1/categories", json={"name": name, **extra})
    assert response.status_code == 201, response.text
    return response.json()


BURGER = {
    "name": "Hambúrguer Artesanal",
    "description": "Brioche, carne e cheddar.",
    "ingredients": "brioche, carne, cheddar, alface e molho da casa",
    "allergens": "trigo, leite e ovos",
    "price": "12.90",
}


def create_product(admin: AdminClient, category_id: str, **overrides) -> dict:
    response = admin.post("/api/v1/products", json={**BURGER, "category_id": category_id, **overrides})
    assert response.status_code == 201, response.text
    return response.json()
