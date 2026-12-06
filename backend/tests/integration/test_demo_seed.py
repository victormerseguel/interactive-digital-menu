import pytest
from sqlalchemy.orm import sessionmaker

from app.application.demo_seed import DEMO, SeedServices, performance_spec, seed_restaurant
from app.cli import seed as seed_cli
from app.infrastructure.images import PillowImageProcessor
from app.infrastructure.security import Argon2PasswordHasher, JwtTokenService
from app.infrastructure.uow import SqlAlchemyUnitOfWork

from .conftest import DEFAULT_PASSWORD


@pytest.fixture
def services(db_engine, storage):
    factory = sessionmaker(bind=db_engine, autoflush=False, expire_on_commit=False)
    return SeedServices(
        uow_factory=lambda: SqlAlchemyUnitOfWork(factory),
        hasher=Argon2PasswordHasher(),
        tokens=JwtTokenService("x" * 40),
        storage=storage,
        images=PillowImageProcessor(),
        load_media=seed_cli.load_seed_file,
    )


def test_demo_seed_creates_the_documented_menu_and_is_idempotent(client, services, storage):
    first = seed_restaurant(
        services, DEMO, owner_email="demo@mangaba.example", owner_password=DEFAULT_PASSWORD
    )
    assert first.restaurant_created
    assert len(first.products_created) == 5
    assert len(first.publications_created) == 5
    objects = len(storage.objects)

    second = seed_restaurant(services, DEMO, owner_email="other@example.com", owner_password=DEFAULT_PASSWORD)
    assert not second.restaurant_created
    assert (second.categories_created, second.products_created, second.publications_created) == ([], [], [])
    assert len(storage.objects) == objects  # no duplicated uploads

    restaurant = client.get("/api/v1/public/restaurants/mangaba").json()
    assert restaurant["name"] == "Mangaba Brunch & Burger"
    assert restaurant["currency"] == "EUR"
    assert restaurant["logo_url"]
    assert [c["name"] for c in restaurant["categories"]] == ["Brunch", "Burgers", "Bebidas"]

    items = client.get("/api/v1/public/restaurants/mangaba/feed").json()["items"]
    names = [i["product"]["name"] for i in items]
    assert names == [
        "Bowl de Açaí",
        "Tapioca de Queijo",
        "Hambúrguer Artesanal",
        "Pão de Queijo",
        "Suco de Mangaba",
    ]
    burger = items[2]
    assert burger["product"]["price"] == "12.90"
    assert burger["product"]["ingredients"] == "brioche, carne, cheddar, alface e molho da casa"
    assert burger["product"]["allergens"] == "trigo, leite e ovos"
    assert burger["product"]["is_available"] is False
    assert [s["content_type"] for s in burger["slides"]] == ["image", "video", "product_info"]
    video = burger["slides"][1]
    assert video["mime_type"] == "video/mp4"
    assert video["poster_url"]
    assert all(s["alt_text"] for s in burger["slides"] if s["content_type"] in {"image", "video"})
    assert [s["content_type"] for s in items[1]["slides"]] == ["image", "text", "product_info"]


def test_demo_owner_can_log_in(client, services):
    seed_restaurant(services, DEMO, owner_email="demo@mangaba.example", owner_password=DEFAULT_PASSWORD)
    response = client.post(
        "/api/v1/auth/login", json={"email": "demo@mangaba.example", "password": DEFAULT_PASSWORD}
    )
    assert response.status_code == 200
    assert response.json()["user"]["role"] == "owner"


def test_performance_seed_has_20_products_with_3_slides(client, services):
    report = seed_restaurant(
        SeedServices(
            uow_factory=services.uow_factory,
            hasher=services.hasher,
            tokens=services.tokens,
            storage=services.storage,
            images=services.images,
            load_media=seed_cli.performance_image,
        ),
        performance_spec(),
        owner_email="perf@example.com",
        owner_password=DEFAULT_PASSWORD,
    )
    assert len(report.publications_created) == 20
    page = client.get("/api/v1/public/restaurants/mangaba-desempenho/feed", params={"limit": 20}).json()
    assert page["total"] == 20
    assert all(len(item["slides"]) == 3 for item in page["items"])


def test_cli_refuses_production(monkeypatch, capsys):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("JWT_SECRET", "p" * 48)
    monkeypatch.setenv("COOKIE_SECURE", "true")
    monkeypatch.setenv("S3_AUTO_CREATE_BUCKET", "false")
    seed_cli.get_settings.cache_clear()
    try:
        assert seed_cli.main(["demo"]) == 2
    finally:
        seed_cli.get_settings.cache_clear()
    assert "production" in capsys.readouterr().err
