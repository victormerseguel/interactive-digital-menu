"""Restaurant settings, user management and the approved role matrix."""

import pytest

from .conftest import DEFAULT_PASSWORD


def test_owner_updates_identity(owner):
    response = owner.patch(
        "/api/v1/restaurant",
        json={
            "name": "Mangaba",
            "description": "Brunch",
            "primary_color": "#1F4D3A",
            "accent_color": "#d4a017",
        },
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["primary_color"] == "#1f4d3a"
    assert body["description"] == "Brunch"


def test_invalid_color_rejected(owner):
    response = owner.patch("/api/v1/restaurant", json={"primary_color": "verde"})
    assert response.status_code == 422


def test_owner_changes_slug_and_conflict_detected(owner, other_owner):
    assert owner.patch("/api/v1/restaurant", json={"slug": "novo-endereco"}).status_code == 200
    conflict = other_owner.patch("/api/v1/restaurant", json={"slug": "novo-endereco"})
    assert conflict.status_code == 409


def test_restaurant_id_in_body_is_rejected(owner, other_owner):
    response = owner.patch("/api/v1/restaurant", json={"id": other_owner.restaurant_id, "name": "Hack"})
    assert response.status_code == 422


class TestRoleMatrix:
    def test_manager_edits_identity_but_not_slug_or_status(self, owner, member_factory):
        manager = member_factory(owner, "manager")
        assert manager.patch("/api/v1/restaurant", json={"name": "Novo nome"}).status_code == 200
        assert manager.patch("/api/v1/restaurant", json={"slug": "outro-slug"}).status_code == 403
        assert manager.patch("/api/v1/restaurant", json={"is_active": False}).status_code == 403

    def test_editor_cannot_edit_restaurant(self, owner, member_factory):
        editor = member_factory(owner, "editor")
        assert editor.get("/api/v1/restaurant").status_code == 200
        response = editor.patch("/api/v1/restaurant", json={"name": "Novo"})
        assert response.status_code == 403
        assert response.json()["error"]["code"] == "permission_denied"

    @pytest.mark.parametrize("role", ["manager", "editor"])
    def test_only_owner_manages_users(self, owner, member_factory, role):
        member = member_factory(owner, role)
        assert member.get("/api/v1/users").status_code == 403
        created = member.post(
            "/api/v1/users",
            json={"name": "X", "email": "x-new@example.com", "password": DEFAULT_PASSWORD, "role": "editor"},
        )
        assert created.status_code == 403

    def test_permissions_listed_in_session(self, owner, member_factory):
        editor = member_factory(owner, "editor")
        permissions = set(editor.get("/api/v1/auth/me").json()["permissions"])
        assert "change_availability" in permissions
        assert "manage_products" not in permissions


class TestUserManagement:
    def test_owner_creates_and_lists_users(self, owner, member_factory):
        member_factory(owner, "manager")
        users = owner.get("/api/v1/users").json()
        assert {u["role"] for u in users} == {"owner", "manager"}

    def test_cannot_create_second_owner(self, owner):
        response = owner.post(
            "/api/v1/users",
            json={
                "name": "X",
                "email": "second-owner@example.com",
                "password": DEFAULT_PASSWORD,
                "role": "owner",
            },
        )
        assert response.status_code == 422

    def test_owner_cannot_be_demoted_or_deactivated(self, owner):
        owner_id = owner.session["user"]["id"]
        assert owner.patch(f"/api/v1/users/{owner_id}", json={"role": "editor"}).status_code == 409
        assert owner.patch(f"/api/v1/users/{owner_id}", json={"is_active": False}).status_code == 409

    def test_role_change_takes_effect_immediately(self, owner, member_factory):
        manager = member_factory(owner, "manager")
        assert manager.patch("/api/v1/restaurant", json={"name": "A"}).status_code == 200
        owner.patch(f"/api/v1/users/{manager.session['user']['id']}", json={"role": "editor"})
        assert manager.patch("/api/v1/restaurant", json={"name": "B"}).status_code == 403
