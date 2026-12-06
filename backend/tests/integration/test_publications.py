import pytest

from .conftest import MP4_BYTES, create_category, create_product, png_bytes, upload

API = "/api/v1/publications"


@pytest.fixture
def product(owner):
    return create_product(owner, create_category(owner)["id"])


@pytest.fixture
def publication(owner, product):
    response = owner.post(API, json={"product_id": product["id"]})
    assert response.status_code == 201, response.text
    return response.json()


def add_image(admin, publication_id, **extra):
    media = upload(admin, png_bytes())
    payload = {"content_type": "image", "media_id": media["id"], "alt_text": "Hambúrguer no prato", **extra}
    return admin.post(f"{API}/{publication_id}/slides", json=payload)


def test_publication_starts_inactive_with_product_info_slide(publication, product):
    assert publication["is_active"] is False
    assert publication["is_public"] is False
    assert [s["content_type"] for s in publication["slides"]] == ["product_info"]
    assert publication["product"]["id"] == product["id"]
    assert publication["product"]["price"] == "12.90"
    assert publication["product"]["allergens"] == "trigo, leite e ovos"


def test_one_publication_per_product(owner, publication, product):
    response = owner.post(API, json={"product_id": product["id"]})
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "publication_exists"


def test_activation_requires_audiovisual_slide(owner, publication):
    response = owner.post(f"{API}/{publication['id']}/activate")
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "publication_without_media"

    assert add_image(owner, publication["id"]).status_code == 201
    activated = owner.post(f"{API}/{publication['id']}/activate").json()
    assert activated["is_active"] is True
    assert activated["is_public"] is True

    deactivated = owner.post(f"{API}/{publication['id']}/deactivate").json()
    assert deactivated["is_active"] is False


def test_cannot_remove_last_audiovisual_slide_of_active_publication(owner, publication):
    slides = add_image(owner, publication["id"]).json()["slides"]
    owner.post(f"{API}/{publication['id']}/activate")
    image_slide = next(s for s in slides if s["content_type"] == "image")
    response = owner.delete(f"{API}/{publication['id']}/slides/{image_slide['id']}")
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "publication_requires_media"

    info_slide = next(s for s in slides if s["content_type"] == "product_info")
    remaining = owner.delete(f"{API}/{publication['id']}/slides/{info_slide['id']}").json()["slides"]
    assert [(s["content_type"], s["display_order"]) for s in remaining] == [("image", 0)]


def test_slide_validation_rules(owner, publication):
    pid = publication["id"]
    image = upload(owner, png_bytes())
    video = upload(owner, MP4_BYTES, "clip.mp4", "video/mp4")
    cases = [
        ({"content_type": "image", "media_id": image["id"]}, "alt_text"),
        ({"content_type": "image", "media_id": video["id"], "alt_text": "x"}, "media_id"),
        (
            {"content_type": "video", "media_id": video["id"], "alt_text": "x", "poster_id": video["id"]},
            "poster_id",
        ),
        ({"content_type": "text"}, "caption"),
        ({"content_type": "text", "caption": "Oi", "media_id": image["id"]}, "media_id"),
    ]
    for payload, field in cases:
        response = owner.post(f"{API}/{pid}/slides", json=payload)
        assert response.status_code == 422, payload
        assert response.json()["error"]["details"][0]["field"] == field, payload

    ok = owner.post(
        f"{API}/{pid}/slides",
        json={
            "content_type": "video",
            "media_id": video["id"],
            "poster_id": image["id"],
            "alt_text": "Preparo",
        },
    )
    assert ok.status_code == 201
    slide = ok.json()["slides"][-1]
    assert slide["media_id"] == video["id"]
    assert slide["poster_id"] == image["id"]
    assert slide["mime_type"] == "video/mp4"
    assert slide["poster_url"] == image["url"]


def test_slide_limit(owner, publication):
    pid = publication["id"]
    for index in range(9):
        assert (
            owner.post(
                f"{API}/{pid}/slides", json={"content_type": "text", "caption": f"T{index}"}
            ).status_code
            == 201
        )
    response = owner.post(f"{API}/{pid}/slides", json={"content_type": "text", "caption": "extra"})
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "too_many_slides"


def test_update_slide_keeps_unchanged_fields(owner, publication):
    slide = add_image(owner, publication["id"], caption="Legenda").json()["slides"][-1]
    other = upload(owner, png_bytes(color="green"))
    updated = owner.patch(
        f"{API}/{publication['id']}/slides/{slide['id']}", json={"alt_text": "Novo texto alternativo"}
    ).json()["slides"][-1]
    assert updated["alt_text"] == "Novo texto alternativo"
    assert updated["caption"] == "Legenda"
    assert updated["media_id"] == slide["media_id"]

    swapped = owner.patch(
        f"{API}/{publication['id']}/slides/{slide['id']}", json={"media_id": other["id"]}
    ).json()
    assert swapped["slides"][-1]["media_url"] == other["url"]

    cleared = owner.patch(f"{API}/{publication['id']}/slides/{slide['id']}", json={"alt_text": None})
    assert cleared.status_code == 422


def test_reorder_slides_and_publications(owner, publication):
    pid = publication["id"]
    slides = owner.post(f"{API}/{pid}/slides", json={"content_type": "text", "caption": "Texto"}).json()[
        "slides"
    ]
    reversed_ids = [s["id"] for s in reversed(slides)]
    reordered = owner.put(f"{API}/{pid}/slides/order", json={"ids": reversed_ids}).json()["slides"]
    assert [s["id"] for s in reordered] == reversed_ids
    assert [s["display_order"] for s in reordered] == [0, 1]

    assert owner.put(f"{API}/{pid}/slides/order", json={"ids": reversed_ids[:1]}).status_code == 422

    category_id = publication["product"]["category_id"]
    second_product = create_product(owner, category_id, name="Bowl de Açaí")
    second = owner.post(API, json={"product_id": second_product["id"]}).json()
    assert second["display_order"] == 1
    assert owner.put(f"{API}/order", json={"ids": [second["id"], pid]}).status_code == 204
    assert [p["id"] for p in owner.get(API).json()] == [second["id"], pid]


def test_product_info_reflects_current_product_data(owner, publication, product):
    owner.patch(f"/api/v1/products/{product['id']}", json={"price": "13.50"})
    owner.patch(f"/api/v1/products/{product['id']}/availability", json={"is_available": False})
    data = owner.get(f"{API}/{publication['id']}").json()
    assert data["product"]["price"] == "13.50"
    assert data["product"]["is_available"] is False


def test_is_public_depends_on_restaurant_category_and_product(owner, publication, product):
    add_image(owner, publication["id"])
    owner.post(f"{API}/{publication['id']}/activate")
    assert owner.get(f"{API}/{publication['id']}").json()["is_public"] is True
    owner.patch(f"/api/v1/categories/{product['category_id']}", json={"is_active": False})
    assert owner.get(f"{API}/{publication['id']}").json()["is_public"] is False
    owner.patch(f"/api/v1/categories/{product['category_id']}", json={"is_active": True})
    owner.patch("/api/v1/restaurant", json={"is_active": False})
    assert owner.get(f"{API}/{publication['id']}").json()["is_public"] is False


def test_media_used_by_slide_cannot_be_deleted(owner, publication):
    slide = add_image(owner, publication["id"]).json()["slides"][-1]
    response = owner.delete(f"/api/v1/media/{slide['media_id']}")
    assert response.status_code == 409


def test_deleting_product_removes_its_publication(owner, publication, product):
    assert owner.delete(f"/api/v1/products/{product['id']}").status_code == 204
    assert owner.get(f"{API}/{publication['id']}").status_code == 404


class TestIsolation:
    def test_foreign_publication_is_not_found(self, other_owner, publication):
        pid = publication["id"]
        assert other_owner.get(f"{API}/{pid}").status_code == 404
        assert other_owner.post(f"{API}/{pid}/activate").status_code == 404
        assert other_owner.delete(f"{API}/{pid}").status_code == 404
        assert (
            other_owner.post(f"{API}/{pid}/slides", json={"content_type": "text", "caption": "x"}).status_code
            == 404
        )
        assert other_owner.get(API).json() == []

    def test_cannot_publish_foreign_product_or_use_foreign_media(
        self, owner, other_owner, publication, product
    ):
        response = other_owner.post(API, json={"product_id": product["id"]})
        assert response.status_code == 422
        foreign = upload(other_owner, png_bytes())
        response = owner.post(
            f"{API}/{publication['id']}/slides",
            json={"content_type": "image", "media_id": foreign["id"], "alt_text": "x"},
        )
        assert response.status_code == 422
        assert response.json()["error"]["details"][0]["field"] == "media_id"


class TestRoles:
    def test_editor_manages_and_publishes_but_cannot_delete(self, owner, member_factory, publication):
        editor = member_factory(owner, "editor")
        pid = publication["id"]
        slides = add_image(editor, pid).json()["slides"]
        assert editor.post(f"{API}/{pid}/activate").status_code == 200
        assert (
            editor.put(
                f"{API}/{pid}/slides/order", json={"ids": [s["id"] for s in reversed(slides)]}
            ).status_code
            == 200
        )
        assert editor.delete(f"{API}/{pid}/slides/{slides[0]['id']}").status_code == 403
        assert editor.delete(f"{API}/{pid}").status_code == 403

    def test_manager_deletes(self, owner, member_factory, publication):
        manager = member_factory(owner, "manager")
        assert manager.delete(f"{API}/{publication['id']}").status_code == 204
