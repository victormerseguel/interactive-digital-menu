import uuid

import pytest

from app.domain.exceptions import BusinessRuleError, DomainValidationError
from app.domain.media import MediaAsset, MediaKind
from app.domain.publications import (
    ContentType,
    Publication,
    Slide,
    ensure_slide_capacity,
    is_publicly_visible,
    validate_slide_content,
)

RID = uuid.uuid4()


def asset(kind: MediaKind) -> MediaAsset:
    mime, ext = ("image/webp", "webp") if kind is MediaKind.IMAGE else ("video/mp4", "mp4")
    return MediaAsset.create(
        restaurant_id=RID,
        kind=kind,
        mime_type=mime,
        extension=ext,
        size_bytes=10,
        width=None,
        height=None,
        original_name="x",
    )


def slide(publication: Publication, content_type: ContentType, **kwargs) -> Slide:
    content = validate_slide_content(
        content_type=content_type,
        media=kwargs.get("media"),
        poster=kwargs.get("poster"),
        alt_text=kwargs.get("alt_text"),
        caption=kwargs.get("caption"),
    )
    return Slide.create(restaurant_id=RID, publication_id=publication.id, content=content, display_order=0)


@pytest.fixture
def publication():
    return Publication.create(restaurant_id=RID, product_id=uuid.uuid4(), display_order=0)


def test_publication_starts_inactive(publication):
    assert publication.is_active is False


def test_cannot_activate_without_slides(publication):
    with pytest.raises(BusinessRuleError):
        publication.activate([])


def test_cannot_activate_with_only_text_and_info(publication):
    slides = [
        slide(publication, ContentType.TEXT, caption="Receita da avó"),
        slide(publication, ContentType.PRODUCT_INFO),
    ]
    with pytest.raises(BusinessRuleError):
        publication.activate(slides)


@pytest.mark.parametrize("kind", [MediaKind.IMAGE, MediaKind.VIDEO])
def test_activate_with_audiovisual_slide(publication, kind):
    content_type = ContentType.IMAGE if kind is MediaKind.IMAGE else ContentType.VIDEO
    publication.activate(
        [slide(publication, content_type, media=asset(kind), alt_text="Hambúrguer no prato")]
    )
    assert publication.is_active is True


def test_active_publication_cannot_lose_last_audiovisual_slide(publication):
    image = slide(publication, ContentType.IMAGE, media=asset(MediaKind.IMAGE), alt_text="Foto")
    info = slide(publication, ContentType.PRODUCT_INFO)
    publication.activate([image, info])
    with pytest.raises(BusinessRuleError):
        publication.ensure_still_valid([info])
    publication.deactivate()
    publication.ensure_still_valid([info])


class TestSlideValidation:
    def test_image_requires_media(self):
        with pytest.raises(DomainValidationError) as exc:
            validate_slide_content(
                content_type=ContentType.IMAGE, media=None, poster=None, alt_text="x", caption=None
            )
        assert exc.value.field == "media_id"

    def test_image_requires_alt_text(self):
        with pytest.raises(DomainValidationError) as exc:
            validate_slide_content(
                content_type=ContentType.IMAGE,
                media=asset(MediaKind.IMAGE),
                poster=None,
                alt_text=" ",
                caption=None,
            )
        assert exc.value.field == "alt_text"

    def test_media_kind_must_match_content_type(self):
        with pytest.raises(DomainValidationError):
            validate_slide_content(
                content_type=ContentType.IMAGE,
                media=asset(MediaKind.VIDEO),
                poster=None,
                alt_text="x",
                caption=None,
            )
        with pytest.raises(DomainValidationError):
            validate_slide_content(
                content_type=ContentType.VIDEO,
                media=asset(MediaKind.IMAGE),
                poster=None,
                alt_text="x",
                caption=None,
            )

    def test_video_poster_must_be_image(self):
        content = validate_slide_content(
            content_type=ContentType.VIDEO,
            media=asset(MediaKind.VIDEO),
            poster=asset(MediaKind.IMAGE),
            alt_text="Preparo do hambúrguer",
            caption=None,
        )
        assert content.poster_key is not None
        assert content.mime_type == "video/mp4"
        with pytest.raises(DomainValidationError):
            validate_slide_content(
                content_type=ContentType.VIDEO,
                media=asset(MediaKind.VIDEO),
                poster=asset(MediaKind.VIDEO),
                alt_text="x",
                caption=None,
            )

    def test_poster_only_for_video(self):
        with pytest.raises(DomainValidationError):
            validate_slide_content(
                content_type=ContentType.IMAGE,
                media=asset(MediaKind.IMAGE),
                poster=asset(MediaKind.IMAGE),
                alt_text="x",
                caption=None,
            )

    def test_text_requires_caption(self):
        with pytest.raises(DomainValidationError) as exc:
            validate_slide_content(
                content_type=ContentType.TEXT, media=None, poster=None, alt_text=None, caption=""
            )
        assert exc.value.field == "caption"

    @pytest.mark.parametrize("content_type", [ContentType.TEXT, ContentType.PRODUCT_INFO])
    def test_non_media_slides_reject_media(self, content_type):
        with pytest.raises(DomainValidationError):
            validate_slide_content(
                content_type=content_type,
                media=asset(MediaKind.IMAGE),
                poster=None,
                alt_text=None,
                caption="t",
            )

    def test_product_info_does_not_copy_product_data(self):
        content = validate_slide_content(
            content_type=ContentType.PRODUCT_INFO, media=None, poster=None, alt_text="ignored", caption=None
        )
        assert content.media_key is None
        assert content.alt_text is None


def test_slide_capacity_limit():
    ensure_slide_capacity(9)
    with pytest.raises(BusinessRuleError):
        ensure_slide_capacity(10)


@pytest.mark.parametrize(
    ("restaurant", "category", "product", "publication", "visible"),
    [
        (True, True, True, True, True),
        (False, True, True, True, False),
        (True, False, True, True, False),
        (True, True, False, True, False),
        (True, True, True, False, False),
    ],
)
def test_public_visibility(restaurant, category, product, publication, visible):
    assert (
        is_publicly_visible(
            restaurant_active=restaurant,
            category_active=category,
            product_active=product,
            publication_active=publication,
        )
        is visible
    )
