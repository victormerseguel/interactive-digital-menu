import io

from PIL import Image

from .conftest import MP4_BYTES, png_bytes, upload


def test_image_upload_is_reencoded_to_webp_without_metadata(owner, storage):
    image = Image.new("RGB", (3200, 1600), "red")
    exif = Image.Exif()
    exif[0x010F] = "SecretCamera"  # Make
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", exif=exif.tobytes())

    body = upload(owner, buffer.getvalue(), "foto.jpg", "image/jpeg")

    assert body["kind"] == "image"
    assert body["mime_type"] == "image/webp"
    assert (body["width"], body["height"]) == (1600, 800)
    key = next(iter(storage.objects))
    assert key.startswith(f"restaurants/{owner.restaurant_id}/")
    assert key.endswith(".webp")
    assert body["url"].endswith(key)
    stored, content_type = storage.objects[key]
    assert content_type == "image/webp"
    assert b"SecretCamera" not in stored


def test_video_upload_is_stored_as_is(owner, storage):
    body = upload(owner, MP4_BYTES, "clip.mp4", "video/mp4")
    assert body["kind"] == "video"
    assert body["mime_type"] == "video/mp4"
    assert body["width"] is None
    assert storage.objects[next(iter(storage.objects))][0] == MP4_BYTES


def test_svg_and_html_are_rejected_even_with_image_content_type(owner, storage):
    svg = b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>'
    for name, data in (("x.svg", svg), ("x.png", b"<html><body>hi</body></html>")):
        response = owner.post("/api/v1/media", files={"file": (name, data, "image/png")})
        assert response.status_code == 422
        assert response.json()["error"]["details"][0]["field"] == "file"
    assert storage.objects == {}


def test_corrupted_image_with_valid_signature_is_rejected(owner, storage):
    response = owner.post(
        "/api/v1/media", files={"file": ("x.png", b"\x89PNG\r\n\x1a\n" + b"garbage" * 20, "image/png")}
    )
    assert response.status_code == 422
    assert storage.objects == {}


def test_oversized_image_is_rejected(owner, storage):
    data = b"\xff\xd8\xff" + b"\x00" * (8 * 1024 * 1024)
    response = owner.post("/api/v1/media", files={"file": ("big.jpg", data, "image/jpeg")})
    assert response.status_code == 413
    assert storage.objects == {}


def test_request_body_above_upload_limit_is_rejected_before_parsing(owner):
    response = owner.post(
        "/api/v1/media",
        content=b"x",
        headers={"Content-Length": str(60 * 1024 * 1024), "Content-Type": "multipart/form-data; boundary=x"},
    )
    assert response.status_code == 413


def test_json_body_limit_on_other_endpoints(owner):
    response = owner.post(
        "/api/v1/categories",
        content=b"{" + b" " * (2 * 1024 * 1024) + b"}",
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 413


def test_storage_failure_returns_503_and_creates_no_record(owner, storage):
    storage.fail_next_put = True
    response = owner.post("/api/v1/media", files={"file": ("a.png", png_bytes(), "image/png")})
    assert response.status_code == 503
    assert owner.get("/api/v1/media").json()["total"] == 0


def test_list_marks_media_in_use_and_blocks_deletion(owner, storage):
    used = upload(owner, png_bytes())
    unused = upload(owner, png_bytes(color="blue"))
    response = owner.patch("/api/v1/restaurant", json={"logo_media_id": used["id"]})
    assert response.status_code == 200
    assert response.json()["logo_url"] == used["url"]

    page = owner.get("/api/v1/media").json()
    assert page["total"] == 2
    flags = {item["id"]: item["in_use"] for item in page["items"]}
    assert flags == {used["id"]: True, unused["id"]: False}

    blocked = owner.delete(f"/api/v1/media/{used['id']}")
    assert blocked.status_code == 409
    assert blocked.json()["error"]["code"] == "media_in_use"

    assert owner.delete(f"/api/v1/media/{unused['id']}").status_code == 204
    assert len(storage.objects) == 1


def test_logo_must_be_an_image_of_the_same_restaurant(owner, other_owner):
    video = upload(owner, MP4_BYTES, "clip.mp4", "video/mp4")
    response = owner.patch("/api/v1/restaurant", json={"logo_media_id": video["id"]})
    assert response.status_code == 422
    foreign = upload(other_owner, png_bytes())
    response = owner.patch("/api/v1/restaurant", json={"logo_media_id": foreign["id"]})
    assert response.status_code == 422
    assert owner.patch("/api/v1/restaurant", json={"logo_media_id": None}).json()["logo_url"] is None


def test_media_is_isolated_between_restaurants(owner, other_owner):
    mine = upload(owner, png_bytes())
    assert other_owner.get("/api/v1/media").json()["total"] == 0
    assert other_owner.delete(f"/api/v1/media/{mine['id']}").status_code == 404


def test_editor_uploads_but_cannot_delete(owner, member_factory):
    editor = member_factory(owner, "editor")
    asset = upload(editor, png_bytes())
    assert editor.delete(f"/api/v1/media/{asset['id']}").status_code == 403


def test_upload_requires_authentication_and_csrf(client, owner):
    response = owner.post(
        "/api/v1/media",
        files={"file": ("a.png", png_bytes(), "image/png")},
        headers={"X-CSRF-Token": "wrong"},
    )
    assert response.status_code == 403
    client.cookies.clear()
    assert (
        client.post("/api/v1/media", files={"file": ("a.png", png_bytes(), "image/png")}).status_code == 401
    )
