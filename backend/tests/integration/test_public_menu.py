from .conftest import create_category, create_product, png_bytes, upload

PUBLIC = "/api/v1/public/restaurants"


def publish(admin, product_id: str, *, activate: bool = True) -> dict:
    publication = admin.post("/api/v1/publications", json={"product_id": product_id}).json()
    media = upload(admin, png_bytes())
    admin.post(
        f"/api/v1/publications/{publication['id']}/slides",
        json={"content_type": "image", "media_id": media["id"], "alt_text": "Foto ilustrativa"},
    )
    if activate:
        assert admin.post(f"/api/v1/publications/{publication['id']}/activate").status_code == 200
    return publication


def slug(admin) -> str:
    return admin.session["restaurant"]["slug"]


def feed(client, admin, **params):
    return client.get(f"{PUBLIC}/{slug(admin)}/feed", params=params)


def test_public_menu_requires_no_session_and_exposes_only_public_data(client, owner):
    category = create_category(owner, "Burgers")
    product = create_product(owner, category["id"], is_available=False)
    publish(owner, product["id"])
    client.cookies.clear()

    restaurant = client.get(f"{PUBLIC}/{slug(owner)}")
    assert restaurant.status_code == 200
    body = restaurant.json()
    assert body["categories"] == [{"id": category["id"], "name": "Burgers"}]
    assert set(body) == {
        "name",
        "slug",
        "description",
        "logo_url",
        "primary_color",
        "accent_color",
        "currency",
        "categories",
    }
    assert "public" in restaurant.headers["cache-control"]

    page = feed(client, owner)
    assert page.status_code == 200
    item = page.json()["items"][0]
    assert item["product"]["price"] == "12.90"
    assert item["product"]["allergens"] == "trigo, leite e ovos"
    assert item["product"]["is_available"] is False  # unavailable products stay visible (RF06)
    assert set(item["product"]) == {
        "id",
        "name",
        "description",
        "ingredients",
        "allergens",
        "additional_info",
        "price",
        "is_available",
    }
    assert [s["content_type"] for s in item["slides"]] == ["product_info", "image"]
    assert item["slides"][1]["alt_text"] == "Foto ilustrativa"
    assert "restaurant_id" not in str(page.json())


def test_only_fully_active_publications_are_visible(client, owner):
    visible_cat = create_category(owner, "Brunch")
    hidden_cat = create_category(owner, "Bebidas")
    shown = create_product(owner, visible_cat["id"], name="Bowl de Açaí")
    inactive_product = create_product(owner, visible_cat["id"], name="Tapioca", is_active=False)
    in_hidden_category = create_product(owner, hidden_cat["id"], name="Suco")
    draft = create_product(owner, visible_cat["id"], name="Pão de Queijo")
    publish(owner, shown["id"])
    publish(owner, inactive_product["id"])
    publish(owner, in_hidden_category["id"])
    publish(owner, draft["id"], activate=False)
    owner.patch(f"/api/v1/categories/{hidden_cat['id']}", json={"is_active": False})

    names = [i["product"]["name"] for i in feed(client, owner).json()["items"]]
    assert names == ["Bowl de Açaí"]
    assert [c["name"] for c in client.get(f"{PUBLIC}/{slug(owner)}").json()["categories"]] == ["Brunch"]


def test_feed_order_pagination_and_category_filter(client, owner):
    brunch = create_category(owner, "Brunch")
    burgers = create_category(owner, "Burgers")
    ids = []
    for name, category in (("A", brunch), ("B", burgers), ("C", brunch)):
        ids.append(publish(owner, create_product(owner, category["id"], name=name)["id"])["id"])
    owner.put("/api/v1/publications/order", json={"ids": [ids[2], ids[0], ids[1]]})

    first = feed(client, owner, limit=2).json()
    assert first["total"] == 3
    assert [i["product"]["name"] for i in first["items"]] == ["C", "A"]
    second = feed(client, owner, limit=2, offset=2).json()
    assert [i["product"]["name"] for i in second["items"]] == ["B"]
    assert feed(client, owner, offset=3).json()["items"] == []  # finite feed

    filtered = feed(client, owner, category_id=brunch["id"]).json()
    assert [i["product"]["name"] for i in filtered["items"]] == ["C", "A"]
    assert filtered["total"] == 2
    assert feed(client, owner, limit=21).status_code == 422


def test_inactive_or_unknown_restaurant_is_not_found(client, owner):
    owner.patch("/api/v1/restaurant", json={"is_active": False})
    for url in (
        f"{PUBLIC}/{slug(owner)}",
        f"{PUBLIC}/{slug(owner)}/feed",
        f"{PUBLIC}/nao-existe",
        f"{PUBLIC}/nao-existe/feed",
    ):
        response = client.get(url)
        assert response.status_code == 404, url
        assert response.json()["error"]["message"] == "Cardápio não encontrado ou indisponível no momento."


def test_slug_lookup_is_case_insensitive(client, owner):
    assert client.get(f"{PUBLIC}/{slug(owner).upper()}").status_code == 200


def test_category_filter_cannot_reach_other_restaurants(client, owner, other_owner):
    foreign_category = create_category(other_owner, "Secreta")
    publish(other_owner, create_product(other_owner, foreign_category["id"])["id"])
    response = feed(client, owner, category_id=foreign_category["id"])
    assert response.status_code == 200
    assert response.json() == {"items": [], "total": 0, "offset": 0, "limit": 10}


def test_product_changes_are_reflected_immediately(client, owner):
    product = create_product(owner, create_category(owner)["id"])
    publish(owner, product["id"])
    owner.patch(f"/api/v1/products/{product['id']}", json={"price": "13.50"})
    owner.patch(f"/api/v1/products/{product['id']}/availability", json={"is_available": False})
    item = feed(client, owner).json()["items"][0]["product"]
    assert item["price"] == "13.50"
    assert item["is_available"] is False
