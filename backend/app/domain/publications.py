"""Audiovisual publications and their slides."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from .common import new_id, optional_text, utc_now
from .exceptions import BusinessRuleError, DomainValidationError
from .media import MediaAsset, MediaKind


class ContentType(StrEnum):
    IMAGE = "image"
    VIDEO = "video"
    TEXT = "text"
    PRODUCT_INFO = "product_info"


AUDIOVISUAL_TYPES = frozenset({ContentType.IMAGE, ContentType.VIDEO})
MAX_SLIDES_PER_PUBLICATION = 10
ALT_TEXT_MAX = 300
CAPTION_MAX = 600


@dataclass(slots=True)
class Publication:
    id: UUID
    restaurant_id: UUID
    product_id: UUID
    display_order: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    @classmethod
    def create(cls, *, restaurant_id: UUID, product_id: UUID, display_order: int) -> "Publication":
        now = utc_now()
        # Publications always start inactive (they have no slides yet).
        return cls(
            id=new_id(),
            restaurant_id=restaurant_id,
            product_id=product_id,
            display_order=display_order,
            is_active=False,
            created_at=now,
            updated_at=now,
        )

    def activate(self, slides: list["Slide"]) -> None:
        if not has_valid_audiovisual_slide(slides):
            raise BusinessRuleError(
                "A publicação precisa de pelo menos uma tela com foto ou vídeo para ser ativada.",
                code="publication_without_media",
            )
        self.is_active = True
        self.updated_at = utc_now()

    def deactivate(self) -> None:
        self.is_active = False
        self.updated_at = utc_now()

    def ensure_still_valid(self, slides_after_change: list["Slide"]) -> None:
        """An active publication can never be left without audiovisual content."""
        if self.is_active and not has_valid_audiovisual_slide(slides_after_change):
            raise BusinessRuleError(
                "Uma publicação ativa precisa manter pelo menos uma tela com foto ou vídeo. "
                "Desative a publicação antes de remover esta tela.",
                code="publication_requires_media",
            )


@dataclass(slots=True)
class SlideContent:
    """Validated, normalized slide fields."""

    content_type: ContentType
    media_key: str | None
    mime_type: str | None
    poster_key: str | None
    alt_text: str | None
    caption: str | None


def validate_slide_content(
    *,
    content_type: ContentType,
    media: MediaAsset | None,
    poster: MediaAsset | None,
    alt_text: str | None,
    caption: str | None,
) -> SlideContent:
    alt = optional_text(alt_text, field="alt_text", label="Descrição alternativa", max_length=ALT_TEXT_MAX)
    text = optional_text(caption, field="caption", label="Texto", max_length=CAPTION_MAX)

    if content_type in AUDIOVISUAL_TYPES:
        expected = MediaKind.IMAGE if content_type is ContentType.IMAGE else MediaKind.VIDEO
        if media is None:
            raise DomainValidationError("Selecione um arquivo de mídia para esta tela.", field="media_id")
        if media.kind is not expected:
            label = "uma imagem" if expected is MediaKind.IMAGE else "um vídeo"
            raise DomainValidationError(f"Esta tela exige {label}.", field="media_id")
        if not alt:
            raise DomainValidationError(
                "Descreva o conteúdo da mídia para pessoas que não podem vê-la (texto alternativo).",
                field="alt_text",
            )
        if poster is not None:
            if content_type is not ContentType.VIDEO:
                raise DomainValidationError("Imagem de capa só se aplica a vídeos.", field="poster_id")
            if poster.kind is not MediaKind.IMAGE:
                raise DomainValidationError("A capa do vídeo deve ser uma imagem.", field="poster_id")
        return SlideContent(
            content_type=content_type,
            media_key=media.storage_key,
            mime_type=media.mime_type,
            poster_key=poster.storage_key if poster else None,
            alt_text=alt,
            caption=text,
        )

    if media is not None or poster is not None:
        raise DomainValidationError("Este tipo de tela não aceita arquivos de mídia.", field="media_id")
    if content_type is ContentType.TEXT and not text:
        raise DomainValidationError("Informe o texto desta tela.", field="caption")
    # product_info slides read current product data; they never copy price or allergens.
    return SlideContent(
        content_type=content_type,
        media_key=None,
        mime_type=None,
        poster_key=None,
        alt_text=None,
        caption=text,
    )


@dataclass(slots=True)
class Slide:
    id: UUID
    restaurant_id: UUID
    publication_id: UUID
    content_type: ContentType
    media_key: str | None
    mime_type: str | None
    poster_key: str | None
    alt_text: str | None
    caption: str | None
    display_order: int
    created_at: datetime
    updated_at: datetime

    @classmethod
    def create(
        cls, *, restaurant_id: UUID, publication_id: UUID, content: SlideContent, display_order: int
    ) -> "Slide":
        now = utc_now()
        return cls(
            id=new_id(),
            restaurant_id=restaurant_id,
            publication_id=publication_id,
            content_type=content.content_type,
            media_key=content.media_key,
            mime_type=content.mime_type,
            poster_key=content.poster_key,
            alt_text=content.alt_text,
            caption=content.caption,
            display_order=display_order,
            created_at=now,
            updated_at=now,
        )

    def apply_content(self, content: SlideContent) -> None:
        self.content_type = content.content_type
        self.media_key = content.media_key
        self.mime_type = content.mime_type
        self.poster_key = content.poster_key
        self.alt_text = content.alt_text
        self.caption = content.caption
        self.updated_at = utc_now()


def has_valid_audiovisual_slide(slides: list[Slide]) -> bool:
    return any(s.content_type in AUDIOVISUAL_TYPES and s.media_key and s.alt_text for s in slides)


def ensure_slide_capacity(current_count: int) -> None:
    if current_count >= MAX_SLIDES_PER_PUBLICATION:
        raise BusinessRuleError(
            f"Uma publicação pode ter no máximo {MAX_SLIDES_PER_PUBLICATION} telas.", code="too_many_slides"
        )


def is_publicly_visible(
    *, restaurant_active: bool, category_active: bool, product_active: bool, publication_active: bool
) -> bool:
    """A publication is public only when every level of the hierarchy is active.

    Product availability is intentionally not part of this rule: unavailable products
    stay visible with an explicit warning.
    """
    return restaurant_active and category_active and product_active and publication_active
