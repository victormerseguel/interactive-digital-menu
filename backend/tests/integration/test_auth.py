"""RF01, RF02 and RNF01: registration, login, session, logout and throttling."""

import pytest
from sqlalchemy import text

from app.infrastructure.config import get_settings

from .conftest import DEFAULT_PASSWORD, AdminClient, login_as, register, unique


def test_health(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


class TestRegistration:
    def test_creates_restaurant_and_owner_and_starts_session(self, client, db_engine):
        response = register(client, slug="cafe-central", email="Dona@Example.com", name="Café Central")
        assert response.status_code == 201, response.text
        body = response.json()
        assert body["restaurant"]["slug"] == "cafe-central"
        assert body["restaurant"]["currency"] == "EUR"
        assert body["user"]["email"] == "dona@example.com"
        assert body["user"]["role"] == "owner"
        assert "manage_users" in body["permissions"]
        assert "password" not in response.text
        settings = get_settings()
        assert client.cookies.get(settings.session_cookie_name)
        assert client.cookies.get(settings.csrf_cookie_name)

        with db_engine.connect() as conn:
            stored = conn.execute(
                text("SELECT password_hash FROM users WHERE email = 'dona@example.com'")
            ).scalar_one()
        assert stored.startswith("$argon2id$")
        assert DEFAULT_PASSWORD not in stored

    def test_session_cookie_is_httponly_and_samesite(self, client):
        response = register(client)
        cookies = response.headers.get_list("set-cookie")
        session_cookie = next(c for c in cookies if c.startswith(get_settings().session_cookie_name))
        assert "HttpOnly" in session_cookie
        assert "SameSite=lax" in session_cookie
        assert "Max-Age=1800" in session_cookie or "Max-Age=1799" in session_cookie

    def test_duplicate_slug_is_rejected(self, client):
        assert register(client, slug="duplicado").status_code == 201
        response = register(client, slug="duplicado")
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "slug_taken"

    def test_duplicate_email_is_rejected_case_insensitively(self, client):
        assert register(client, email="same@example.com").status_code == 201
        response = register(client, email="SAME@example.com")
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "email_unavailable"

    def test_failed_registration_creates_nothing(self, client, db_engine):
        register(client, email="taken@example.com")
        register(client, slug="never-created", email="taken@example.com")
        with db_engine.connect() as conn:
            count = conn.execute(
                text("SELECT count(*) FROM restaurants WHERE slug = 'never-created'")
            ).scalar_one()
        assert count == 0

    @pytest.mark.parametrize(
        ("restaurant", "owner", "field"),
        [
            ({"name": "X", "slug": "Com Espaço"}, {}, "restaurant.slug"),
            ({"name": "X", "slug": "admin"}, {}, "restaurant.slug"),
            ({"name": "", "slug": "valid-slug"}, {}, "restaurant.name"),
            ({"name": "X", "slug": "valid-slug"}, {"password": "curta"}, "owner.password"),
            ({"name": "X", "slug": "valid-slug"}, {"email": "invalido"}, "owner.email"),
        ],
    )
    def test_validation_errors(self, client, restaurant, owner, field):
        payload = {
            "restaurant": restaurant,
            "owner": {"name": "Dona", "email": "valid@example.com", "password": DEFAULT_PASSWORD, **owner},
        }
        response = client.post("/api/v1/auth/register", json=payload)
        assert response.status_code == 422
        body = response.json()["error"]
        assert body["code"] == "validation_error"
        assert field in [d["field"] for d in body["details"]]

    def test_client_cannot_choose_ids_or_roles(self, client):
        payload = {
            "restaurant": {"name": "X", "slug": "valid-slug", "id": "00000000-0000-0000-0000-000000000001"},
            "owner": {
                "name": "Dona",
                "email": "v@example.com",
                "password": DEFAULT_PASSWORD,
                "role": "owner",
            },
        }
        assert client.post("/api/v1/auth/register", json=payload).status_code == 422


class TestLogin:
    def test_login_and_me(self, client):
        email = f"{unique('login')}@example.com"
        register(client, email=email)
        response = login_as(client, email.upper())
        assert response.status_code == 200
        me = client.get("/api/v1/auth/me")
        assert me.status_code == 200
        assert me.json()["user"]["email"] == email
        assert me.json()["expires_at"]

    def test_invalid_credentials_do_not_reveal_account_existence(self, client):
        email = f"{unique('exists')}@example.com"
        register(client, email=email)
        wrong_password = login_as(client, email, "senha-errada-123456")
        unknown_email = login_as(client, "ninguem@example.com", "senha-errada-123456")
        assert wrong_password.status_code == unknown_email.status_code == 401
        assert wrong_password.json() == unknown_email.json()

    def test_me_requires_session(self, client):
        client.cookies.clear()
        response = client.get("/api/v1/auth/me")
        assert response.status_code == 401
        assert response.json()["error"]["code"] == "not_authenticated"

    def test_tampered_token_is_rejected(self, client):
        register(client)
        name = get_settings().session_cookie_name
        token = client.cookies.get(name)
        client.cookies.set(name, token[:-2] + ("AA" if not token.endswith("AA") else "BB"))
        assert client.get("/api/v1/auth/me").status_code == 401

    def test_inactive_user_cannot_login(self, client, owner, member_factory):
        editor = member_factory(owner, "editor")
        owner.patch(f"/api/v1/users/{editor.session['user']['id']}", json={"is_active": False})
        assert login_as(client, editor.session["user"]["email"]).status_code == 401
        # The existing session stops working immediately as well.
        assert editor.get("/api/v1/auth/me").status_code == 401


class TestLockout:
    def test_five_failures_lock_account_and_origin_for_fifteen_minutes(self, client):
        email = f"{unique('lock')}@example.com"
        register(client, email=email)
        for _ in range(5):
            assert login_as(client, email, "senha-errada-123456", ip="198.51.100.7").status_code == 401
        locked = login_as(client, email, ip="198.51.100.7")  # correct password, still locked
        assert locked.status_code == 429
        assert 0 < int(locked.headers["Retry-After"]) <= 15 * 60 + 1
        assert locked.json()["error"]["code"] == "too_many_attempts"

    def test_lock_is_per_origin(self, client):
        email = f"{unique('lock')}@example.com"
        register(client, email=email)
        for _ in range(5):
            login_as(client, email, "senha-errada-123456", ip="198.51.100.8")
        assert login_as(client, email, ip="198.51.100.9").status_code == 200

    def test_lock_expires_after_fifteen_minutes(self, client, db_engine):
        email = f"{unique('lock')}@example.com"
        register(client, email=email)
        for _ in range(5):
            login_as(client, email, "senha-errada-123456", ip="198.51.100.10")
        with db_engine.begin() as conn:
            conn.execute(
                text("UPDATE login_attempts SET attempted_at = attempted_at - interval '16 minutes'")
            )
        assert login_as(client, email, ip="198.51.100.10").status_code == 200

    def test_successful_login_resets_counter(self, client):
        email = f"{unique('lock')}@example.com"
        register(client, email=email)
        for _ in range(4):
            login_as(client, email, "senha-errada-123456", ip="198.51.100.11")
        assert login_as(client, email, ip="198.51.100.11").status_code == 200
        for _ in range(4):
            login_as(client, email, "senha-errada-123456", ip="198.51.100.11")
        assert login_as(client, email, ip="198.51.100.11").status_code == 200

    def test_account_wide_limit_when_origin_rotates(self, client):
        # Bounds guessing even if the client address can be spoofed (X-Forwarded-For).
        email = f"{unique('rotate')}@example.com"
        register(client, email=email)
        for i in range(20):
            login_as(client, email, "senha-errada-123456", ip=f"192.0.2.{i + 1}")
        assert login_as(client, email, ip="192.0.2.200").status_code == 429

    def test_ip_wide_limit_against_password_spraying(self, client):
        for i in range(30):
            login_as(client, f"spray{i}@example.com", "senha-errada-123456", ip="198.51.100.12")
        email = f"{unique('victim')}@example.com"
        register(client, email=email)
        assert login_as(client, email, ip="198.51.100.12").status_code == 429


class TestLogoutAndCsrf:
    def test_logout_revokes_token(self, client):
        response = register(client)
        admin = AdminClient(client, response.json())
        old_cookies = dict(admin.cookies)
        assert admin.post("/api/v1/auth/logout").status_code == 204
        client.cookies.clear()
        for name, value in old_cookies.items():
            client.cookies.set(name, value)
        replay = client.get("/api/v1/auth/me")
        assert replay.status_code == 401
        assert replay.json()["error"]["code"] == "session_revoked"

    def test_unsafe_request_without_csrf_header_is_rejected(self, owner):
        response = owner.patch("/api/v1/restaurant", json={"name": "Novo"}, headers={"X-CSRF-Token": ""})
        assert response.status_code == 403
        assert response.json()["error"]["code"] == "csrf_failed"

    def test_csrf_token_from_another_session_is_rejected(self, owner, other_owner):
        response = owner.patch(
            "/api/v1/restaurant", json={"name": "Novo"}, headers={"X-CSRF-Token": other_owner.csrf}
        )
        assert response.status_code == 403

    def test_foreign_origin_is_rejected(self, owner):
        response = owner.patch(
            "/api/v1/restaurant", json={"name": "Novo"}, headers={"Origin": "https://evil.example"}
        )
        assert response.status_code == 403
        assert response.json()["error"]["code"] == "origin_not_allowed"

    def test_allowed_origin_passes(self, owner):
        response = owner.patch(
            "/api/v1/restaurant", json={"name": "Novo"}, headers={"Origin": "http://localhost:3000"}
        )
        assert response.status_code == 200


def test_admin_responses_are_not_cacheable(owner):
    response = owner.get("/api/v1/auth/me")
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
