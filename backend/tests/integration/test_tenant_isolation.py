"""Tenant isolation: a user of restaurant A can never read or change data of restaurant B."""

import uuid

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError


def test_session_is_bound_to_own_restaurant(owner, other_owner):
    assert owner.get("/api/v1/restaurant").json()["id"] == owner.restaurant_id
    assert other_owner.get("/api/v1/restaurant").json()["id"] == other_owner.restaurant_id
    assert owner.restaurant_id != other_owner.restaurant_id


def test_updates_only_affect_own_restaurant(owner, other_owner):
    owner.patch("/api/v1/restaurant", json={"name": "Somente A"})
    assert other_owner.get("/api/v1/restaurant").json()["name"] == "Restaurante B"


def test_cannot_list_or_change_users_of_another_restaurant(owner, other_owner, member_factory):
    editor_b = member_factory(other_owner, "editor")
    ids_a = {u["id"] for u in owner.get("/api/v1/users").json()}
    assert editor_b.session["user"]["id"] not in ids_a

    response = owner.patch(f"/api/v1/users/{editor_b.session['user']['id']}", json={"is_active": False})
    assert response.status_code == 404
    assert editor_b.get("/api/v1/auth/me").status_code == 200


def test_unknown_ids_return_404(owner):
    assert owner.patch(f"/api/v1/users/{uuid.uuid4()}", json={"name": "X"}).status_code == 404


@pytest.mark.parametrize(
    "statement",
    [
        # Product of restaurant B pointing at a category of restaurant A.
        """
        INSERT INTO products
            (id, restaurant_id, category_id, name, description, ingredients, allergens, price)
        VALUES (gen_random_uuid(), :b, :category_a, 'X', 'd', 'i', 'a', 1)
        """,
    ],
)
def test_database_rejects_cross_tenant_relationships(db_engine, owner, other_owner, statement):
    with db_engine.begin() as conn:
        category_a = conn.execute(
            text(
                "INSERT INTO categories (id, restaurant_id, name) "
                "VALUES (gen_random_uuid(), :a, 'Cat A') RETURNING id"
            ),
            {"a": owner.restaurant_id},
        ).scalar_one()
    with pytest.raises(IntegrityError), db_engine.begin() as conn:
        conn.execute(text(statement), {"b": other_owner.restaurant_id, "category_a": category_a})
