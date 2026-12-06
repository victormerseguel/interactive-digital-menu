"""SQLAlchemy ORM models (persistence representation of the domain entities).

Multi-tenant integrity: every business table has ``UNIQUE (restaurant_id, id)`` and
relationships use composite foreign keys that include ``restaurant_id``, so rows can
never reference data that belongs to another restaurant (see ADR-0003).
"""

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    Integer,
    MetaData,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.domain.auth import Role
from app.domain.media import MediaKind
from app.domain.publications import ContentType

NAMING_CONVENTION = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_N_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def _enum(enum_cls: type, name: str) -> Enum:
    return Enum(enum_cls, name=name, values_callable=lambda e: [m.value for m in e], validate_strings=True)


def _id() -> Mapped[uuid.UUID]:
    return mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)


def _created() -> Mapped[datetime]:
    return mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())


def _updated() -> Mapped[datetime]:
    return mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())


class RestaurantModel(Base):
    __tablename__ = "restaurants"
    __table_args__ = (
        CheckConstraint(
            "primary_color IS NULL OR primary_color ~ '^#[0-9a-f]{6}$'", name="primary_color_hex"
        ),
        CheckConstraint("accent_color IS NULL OR accent_color ~ '^#[0-9a-f]{6}$'", name="accent_color_hex"),
        CheckConstraint("currency ~ '^[A-Z]{3}$'", name="currency_iso"),
        CheckConstraint("slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'", name="slug_format"),
        ForeignKeyConstraint(
            ["id", "logo_key"],
            ["media_assets.restaurant_id", "media_assets.storage_key"],
            name="fk_restaurants_logo_media_assets",
            use_alter=True,
            ondelete="RESTRICT",
        ),
    )

    id: Mapped[uuid.UUID] = _id()
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    slug: Mapped[str] = mapped_column(String(60), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(Text)
    logo_key: Mapped[str | None] = mapped_column(String(255))
    primary_color: Mapped[str | None] = mapped_column(String(7))
    accent_color: Mapped[str | None] = mapped_column(String(7))
    currency: Mapped[str] = mapped_column(String(3), nullable=False, server_default="EUR")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    created_at: Mapped[datetime] = _created()
    updated_at: Mapped[datetime] = _updated()


class UserModel(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("email = lower(email)", name="email_lowercase"),
        Index("ix_users_restaurant_id", "restaurant_id"),
    )

    id: Mapped[uuid.UUID] = _id()
    restaurant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(254), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[Role] = mapped_column(_enum(Role, "user_role"), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    created_at: Mapped[datetime] = _created()
    updated_at: Mapped[datetime] = _updated()


class CategoryModel(Base):
    __tablename__ = "categories"
    __table_args__ = (
        UniqueConstraint("restaurant_id", "id"),
        Index(
            "uq_categories_restaurant_id_lower_name", "restaurant_id", func.lower(text("name")), unique=True
        ),
        Index("ix_categories_restaurant_id_display_order", "restaurant_id", "display_order"),
        CheckConstraint("display_order >= 0", name="display_order_non_negative"),
    )

    id: Mapped[uuid.UUID] = _id()
    restaurant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    created_at: Mapped[datetime] = _created()
    updated_at: Mapped[datetime] = _updated()


class ProductModel(Base):
    __tablename__ = "products"
    __table_args__ = (
        UniqueConstraint("restaurant_id", "id"),
        ForeignKeyConstraint(
            ["restaurant_id", "category_id"],
            ["categories.restaurant_id", "categories.id"],
            name="fk_products_restaurant_category",
            ondelete="RESTRICT",
        ),
        CheckConstraint("price >= 0", name="price_non_negative"),
        Index("ix_products_restaurant_id_category_id", "restaurant_id", "category_id"),
    )

    id: Mapped[uuid.UUID] = _id()
    restaurant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False
    )
    category_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    ingredients: Mapped[str] = mapped_column(Text, nullable=False)
    allergens: Mapped[str] = mapped_column(Text, nullable=False)
    additional_info: Mapped[str | None] = mapped_column(Text)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    is_available: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    created_at: Mapped[datetime] = _created()
    updated_at: Mapped[datetime] = _updated()


class MediaAssetModel(Base):
    __tablename__ = "media_assets"
    __table_args__ = (
        UniqueConstraint("restaurant_id", "id"),
        UniqueConstraint("restaurant_id", "storage_key"),
        CheckConstraint("size_bytes > 0", name="size_positive"),
        Index("ix_media_assets_restaurant_id_created_at", "restaurant_id", "created_at"),
    )

    id: Mapped[uuid.UUID] = _id()
    restaurant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False
    )
    storage_key: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    kind: Mapped[MediaKind] = mapped_column(_enum(MediaKind, "media_kind"), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(50), nullable=False)
    size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    width: Mapped[int | None] = mapped_column(Integer)
    height: Mapped[int | None] = mapped_column(Integer)
    original_name: Mapped[str | None] = mapped_column(String(200))
    created_at: Mapped[datetime] = _created()


class PublicationModel(Base):
    __tablename__ = "publications"
    __table_args__ = (
        UniqueConstraint("restaurant_id", "id"),
        ForeignKeyConstraint(
            ["restaurant_id", "product_id"],
            ["products.restaurant_id", "products.id"],
            name="fk_publications_restaurant_product",
            ondelete="CASCADE",
        ),
        CheckConstraint("display_order >= 0", name="display_order_non_negative"),
        Index("ix_publications_restaurant_id_display_order", "restaurant_id", "display_order"),
    )

    id: Mapped[uuid.UUID] = _id()
    restaurant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False
    )
    # One publication per product.
    product_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False, unique=True)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    created_at: Mapped[datetime] = _created()
    updated_at: Mapped[datetime] = _updated()


class PublicationSlideModel(Base):
    __tablename__ = "publication_slides"
    __table_args__ = (
        ForeignKeyConstraint(
            ["restaurant_id", "publication_id"],
            ["publications.restaurant_id", "publications.id"],
            name="fk_publication_slides_restaurant_publication",
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(
            ["restaurant_id", "media_key"],
            ["media_assets.restaurant_id", "media_assets.storage_key"],
            name="fk_publication_slides_restaurant_media",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["restaurant_id", "poster_key"],
            ["media_assets.restaurant_id", "media_assets.storage_key"],
            name="fk_publication_slides_restaurant_poster",
            ondelete="RESTRICT",
        ),
        # Deferrable so a reorder can swap positions inside one transaction.
        UniqueConstraint("publication_id", "display_order", deferrable=True, initially="DEFERRED"),
        CheckConstraint("display_order >= 0", name="display_order_non_negative"),
        CheckConstraint(
            "content_type NOT IN ('image', 'video') OR (media_key IS NOT NULL AND mime_type IS NOT NULL "
            "AND alt_text IS NOT NULL AND length(btrim(alt_text)) > 0)",
            name="media_slide_requires_media_and_alt",
        ),
        CheckConstraint(
            "content_type IN ('image', 'video') OR (media_key IS NULL AND poster_key IS NULL)",
            name="non_media_slide_has_no_media",
        ),
        CheckConstraint("content_type = 'video' OR poster_key IS NULL", name="poster_only_for_video"),
        CheckConstraint(
            "content_type <> 'text' OR (caption IS NOT NULL AND length(btrim(caption)) > 0)",
            name="text_slide_requires_caption",
        ),
        Index("ix_publication_slides_restaurant_id_media_key", "restaurant_id", "media_key"),
        Index("ix_publication_slides_restaurant_id_poster_key", "restaurant_id", "poster_key"),
    )

    id: Mapped[uuid.UUID] = _id()
    restaurant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False
    )
    publication_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    content_type: Mapped[ContentType] = mapped_column(
        _enum(ContentType, "slide_content_type"), nullable=False
    )
    media_key: Mapped[str | None] = mapped_column(String(255))
    mime_type: Mapped[str | None] = mapped_column(String(50))
    poster_key: Mapped[str | None] = mapped_column(String(255))
    alt_text: Mapped[str | None] = mapped_column(Text)
    caption: Mapped[str | None] = mapped_column(Text)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = _created()
    updated_at: Mapped[datetime] = _updated()


class RevokedTokenModel(Base):
    __tablename__ = "revoked_tokens"
    __table_args__ = (Index("ix_revoked_tokens_expires_at", "expires_at"),)

    jti: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime] = _created()


class LoginAttemptModel(Base):
    __tablename__ = "login_attempts"
    __table_args__ = (
        Index("ix_login_attempts_email_ip_address_attempted_at", "email", "ip_address", "attempted_at"),
        Index("ix_login_attempts_ip_address_attempted_at", "ip_address", "attempted_at"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    email: Mapped[str] = mapped_column(String(254), nullable=False)
    ip_address: Mapped[str] = mapped_column(String(64), nullable=False)
    succeeded: Mapped[bool] = mapped_column(Boolean, nullable=False)
    attempted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
