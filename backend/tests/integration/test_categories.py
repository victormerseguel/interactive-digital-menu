"""RF03 — category management."""

import uuid

import pytest

from .conftest import create_category, create_product


def test_create_list_and_get(owner):
    first = create_category(owner, "Brunch", description="Manhãs")
    second = create_category(owner, "Burgers")
    assert (first["display_order"], second["display_order"]) == (0, 1)
    assert first["is_active"] is True

    listed = owner.get("/api/v1/categories").json()
    assert [c["name"] for c in listed] == ["Brunch", "Burgers"]
    assert owner.get(f"/api/v1/categories/{first['id']}").json()["description"] == "Manhãs"


def test_name_unique_per_restaurant_case_insensitive(owner, other_owner):
    create_category(owner, "Bebidas")
    duplicate = owner.post("/api/v1/categories", json={"name": " bebidas "})
    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "category_name_conflict"
    # Same name is allowed in another restaurant.
    create_category(other_owner, "Bebidas")


def test_update_and_rename_conflict(owner):
    a = create_category(owner, "A")
    create_category(owner, "B")
    response = owner.patch(f"/api/v1/categories/{a['id']}", json={"name": "Entradas", "is_active": False})
    assert response.status_code == 200
    assert response.json()["is_active"] is False
    assert owner.patch(f"/api/v1/categories/{a['id']}", json={"name": "b"}).status_code == 409


def test_reorder_requires_full_list(owner):
    ids = [create_category(owner, name)["id"] for name in ("Um", "Dois", "Três")]
    reordered = owner.put("/api/v1/categories/order", json={"ids": [ids[2], ids[0], ids[1]]})
    assert reordered.status_code == 200
    assert [c["name"] for c in owner.get("/api/v1/categories").json()] == ["Três", "Um", "Dois"]

    assert owner.put("/api/v1/categories/order", json={"ids": ids[:2]}).status_code == 422
    assert owner.put("/api/v1/categories/order", json={"ids": [ids[0], ids[0], ids[1]]}).status_code == 422


def test_delete_blocked_while_products_exist(owner):
    category = create_category(owner)
    product = create_product(owner, category["id"])
    blocked = owner.delete(f"/api/v1/categories/{category['id']}")
    assert blocked.status_code == 409
    assert blocked.json()["error"]["code"] == "category_has_products"
    owner.delete(f"/api/v1/products/{product['id']}")
    assert owner.delete(f"/api/v1/categories/{category['id']}").status_code == 204
    assert owner.get(f"/api/v1/categories/{category['id']}").status_code == 404


@pytest.mark.parametrize("role", ["editor"])
def test_editor_cannot_manage_categories(owner, member_factory, role):
    category = create_category(owner)
    editor = member_factory(owner, role)
    assert editor.get("/api/v1/categories").status_code == 200
    assert editor.post("/api/v1/categories", json={"name": "X"}).status_code == 403
    assert editor.patch(f"/api/v1/categories/{category['id']}", json={"name": "X"}).status_code == 403
    assert editor.delete(f"/api/v1/categories/{category['id']}").status_code == 403


def test_manager_manages_categories(owner, member_factory):
    manager = member_factory(owner, "manager")
    assert manager.post("/api/v1/categories", json={"name": "Sobremesas"}).status_code == 201


class TestIsolation:
    def test_cannot_read_update_or_delete_other_restaurant_category(self, owner, other_owner):
        foreign = create_category(other_owner, "Privada")
        assert owner.get(f"/api/v1/categories/{foreign['id']}").status_code == 404
        assert owner.patch(f"/api/v1/categories/{foreign['id']}", json={"name": "X"}).status_code == 404
        assert owner.delete(f"/api/v1/categories/{foreign['id']}").status_code == 404
        assert foreign["id"] not in {c["id"] for c in owner.get("/api/v1/categories").json()}
        assert other_owner.get(f"/api/v1/categories/{foreign['id']}").json()["name"] == "Privada"

    def test_cannot_include_foreign_ids_in_reorder(self, owner, other_owner):
        mine = create_category(owner, "Minha")
        foreign = create_category(other_owner, "Alheia")
        response = owner.put("/api/v1/categories/order", json={"ids": [foreign["id"], mine["id"]]})
        assert response.status_code == 422

    def test_unknown_id(self, owner):
        assert owner.get(f"/api/v1/categories/{uuid.uuid4()}").status_code == 404
