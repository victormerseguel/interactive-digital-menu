"""RF04, RF05, RF06 — products and availability."""

import uuid

from sqlalchemy import text

from .conftest import BURGER, create_category, create_product


def test_create_product_with_decimal_price(owner, db_engine):
    category = create_category(owner)
    product = create_product(owner, category["id"])
    assert product["price"] == "12.90"
    assert product["allergens"] == "trigo, leite e ovos"
    assert product["is_available"] is True
    assert product["category"]["name"] == "Burgers"
    with db_engine.connect() as conn:
        stored = conn.execute(
            text("SELECT price FROM products WHERE id = :id"), {"id": product["id"]}
        ).scalar_one()
    assert str(stored) == "12.90"


def test_numeric_price_input_is_accepted(owner):
    category = create_category(owner)
    assert create_product(owner, category["id"], price=7.5)["price"] == "7.50"


def test_price_validation(owner):
    category = create_category(owner)
    for price in ["-1", "12.999", "abc", "100000000"]:
        response = owner.post(
            "/api/v1/products", json={**BURGER, "category_id": category["id"], "price": price}
        )
        assert response.status_code == 422, price
        assert "price" in [d["field"] for d in response.json()["error"]["details"]]


def test_required_text_fields(owner):
    category = create_category(owner)
    for field in ("name", "description", "ingredients", "allergens"):
        response = owner.post(
            "/api/v1/products", json={**BURGER, "category_id": category["id"], field: "   "}
        )
        assert response.status_code == 422, field


def test_category_must_exist_in_same_restaurant(owner, other_owner):
    foreign_category = create_category(other_owner)
    response = owner.post("/api/v1/products", json={**BURGER, "category_id": foreign_category["id"]})
    assert response.status_code == 422
    assert response.json()["error"]["details"][0]["field"] == "category_id"


def test_update_product_partial(owner):
    category = create_category(owner)
    other_category = create_category(owner, "Brunch")
    product = create_product(owner, category["id"])
    response = owner.patch(
        f"/api/v1/products/{product['id']}",
        json={
            "price": "13.50",
            "additional_info": "Pão sem glúten sob pedido",
            "category_id": other_category["id"],
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["price"] == "13.50"
    assert body["additional_info"] == "Pão sem glúten sob pedido"
    assert body["category"]["name"] == "Brunch"
    assert body["name"] == BURGER["name"]

    cleared = owner.patch(f"/api/v1/products/{product['id']}", json={"additional_info": None})
    assert cleared.json()["additional_info"] is None


def test_availability_toggle_and_filters(owner):
    category = create_category(owner)
    burger = create_product(owner, category["id"])
    create_product(owner, category["id"], name="Pão de Queijo", price="3.50")
    response = owner.patch(f"/api/v1/products/{burger['id']}/availability", json={"is_available": False})
    assert response.status_code == 200
    assert response.json()["is_available"] is False
    assert response.json()["is_active"] is True

    unavailable = owner.get("/api/v1/products", params={"is_available": "false"}).json()
    assert [p["name"] for p in unavailable["items"]] == ["Hambúrguer Artesanal"]
    search = owner.get("/api/v1/products", params={"q": "queijo"}).json()
    assert search["total"] == 1


def test_search_escapes_like_wildcards(owner):
    category = create_category(owner)
    create_product(owner, category["id"], name="Café")
    assert owner.get("/api/v1/products", params={"q": "%"}).json()["total"] == 0
    assert owner.get("/api/v1/products", params={"q": "_"}).json()["total"] == 0


def test_pagination(owner):
    category = create_category(owner)
    for i in range(5):
        create_product(owner, category["id"], name=f"Produto {i}")
    page = owner.get("/api/v1/products", params={"limit": 2, "offset": 2}).json()
    assert page["total"] == 5
    assert [p["name"] for p in page["items"]] == ["Produto 2", "Produto 3"]
    assert owner.get("/api/v1/products", params={"limit": 101}).status_code == 422


def test_dashboard_stats(owner):
    category = create_category(owner)
    product = create_product(owner, category["id"])
    owner.patch(f"/api/v1/products/{product['id']}/availability", json={"is_available": False})
    stats = owner.get("/api/v1/restaurant/stats").json()
    assert stats["categories"] == 1
    assert stats["products"] == 1
    assert stats["unavailable_products"] == 1
    assert stats["publications"] == 0


class TestRoles:
    def test_editor_changes_availability_only(self, owner, member_factory):
        category = create_category(owner)
        product = create_product(owner, category["id"])
        editor = member_factory(owner, "editor")
        assert editor.get(f"/api/v1/products/{product['id']}").status_code == 200
        assert (
            editor.patch(
                f"/api/v1/products/{product['id']}/availability", json={"is_available": False}
            ).status_code
            == 200
        )
        assert editor.patch(f"/api/v1/products/{product['id']}", json={"price": "1.00"}).status_code == 403
        assert (
            editor.post("/api/v1/products", json={**BURGER, "category_id": category["id"]}).status_code == 403
        )
        assert editor.delete(f"/api/v1/products/{product['id']}").status_code == 403

    def test_manager_manages_products(self, owner, member_factory):
        category = create_category(owner)
        manager = member_factory(owner, "manager")
        product = create_product(manager, category["id"])
        assert manager.delete(f"/api/v1/products/{product['id']}").status_code == 204


class TestIsolation:
    def test_cannot_access_products_of_another_restaurant(self, owner, other_owner):
        foreign_product = create_product(other_owner, create_category(other_owner)["id"])
        pid = foreign_product["id"]
        assert owner.get(f"/api/v1/products/{pid}").status_code == 404
        assert owner.patch(f"/api/v1/products/{pid}", json={"price": "0.01"}).status_code == 404
        assert (
            owner.patch(f"/api/v1/products/{pid}/availability", json={"is_available": False}).status_code
            == 404
        )
        assert owner.delete(f"/api/v1/products/{pid}").status_code == 404
        assert owner.get("/api/v1/products").json()["total"] == 0
        still = other_owner.get(f"/api/v1/products/{pid}").json()
        assert still["price"] == "12.90"
        assert still["is_available"] is True

    def test_cannot_move_product_to_foreign_category(self, owner, other_owner):
        product = create_product(owner, create_category(owner)["id"])
        foreign_category = create_category(other_owner, "Alheia")
        response = owner.patch(
            f"/api/v1/products/{product['id']}", json={"category_id": foreign_category["id"]}
        )
        assert response.status_code == 422

    def test_filter_by_foreign_category_returns_nothing(self, owner, other_owner):
        foreign_category = create_category(other_owner)
        create_product(other_owner, foreign_category["id"])
        assert (
            owner.get("/api/v1/products", params={"category_id": foreign_category["id"]}).json()["total"] == 0
        )

    def test_unknown_product(self, owner):
        assert owner.get(f"/api/v1/products/{uuid.uuid4()}").status_code == 404
