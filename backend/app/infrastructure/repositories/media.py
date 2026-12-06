from __future__ import annotations

from uuid import UUID

from sqlalchemy import exists, func, or_, select, union

from app.domain.media import MediaAsset
from app.infrastructure.orm import MediaAssetModel, PublicationSlideModel, RestaurantModel

from .base import SqlRepository, to_entity, to_model


class SqlMediaRepository(SqlRepository):
    def add(self, asset: MediaAsset) -> None:
        self.session.add(to_model(asset, MediaAssetModel))
        self.session.flush()

    def get(self, restaurant_id: UUID, asset_id: UUID) -> MediaAsset | None:
        model = self.session.scalar(
            select(MediaAssetModel).where(
                MediaAssetModel.id == asset_id, MediaAssetModel.restaurant_id == restaurant_id
            )
        )
        return to_entity(model, MediaAsset) if model else None

    def get_by_key(self, restaurant_id: UUID, storage_key: str) -> MediaAsset | None:
        model = self.session.scalar(
            select(MediaAssetModel).where(
                MediaAssetModel.storage_key == storage_key, MediaAssetModel.restaurant_id == restaurant_id
            )
        )
        return to_entity(model, MediaAsset) if model else None

    def list(self, restaurant_id: UUID, *, offset: int, limit: int) -> tuple[list[MediaAsset], int]:
        condition = MediaAssetModel.restaurant_id == restaurant_id
        total = self.session.scalar(select(func.count()).select_from(MediaAssetModel).where(condition)) or 0
        rows = self.session.scalars(
            select(MediaAssetModel)
            .where(condition)
            .order_by(MediaAssetModel.created_at.desc(), MediaAssetModel.id)
            .offset(offset)
            .limit(limit)
        )
        return [to_entity(m, MediaAsset) for m in rows], int(total)

    def is_in_use(self, restaurant_id: UUID, storage_key: str) -> bool:
        used_by_slide = exists().where(
            PublicationSlideModel.restaurant_id == restaurant_id,
            or_(
                PublicationSlideModel.media_key == storage_key,
                PublicationSlideModel.poster_key == storage_key,
            ),
        )
        used_as_logo = exists().where(
            RestaurantModel.id == restaurant_id, RestaurantModel.logo_key == storage_key
        )
        return bool(self.session.scalar(select(used_by_slide | used_as_logo)))

    def keys_in_use(self, restaurant_id: UUID) -> set[str]:
        slides = PublicationSlideModel
        stmt = union(
            select(slides.media_key).where(
                slides.restaurant_id == restaurant_id, slides.media_key.is_not(None)
            ),
            select(slides.poster_key).where(
                slides.restaurant_id == restaurant_id, slides.poster_key.is_not(None)
            ),
            select(RestaurantModel.logo_key).where(
                RestaurantModel.id == restaurant_id, RestaurantModel.logo_key.is_not(None)
            ),
        )
        return {row[0] for row in self.session.execute(stmt)}

    def ids_for_keys(self, restaurant_id: UUID, keys: set[str]) -> dict[str, UUID]:
        if not keys:
            return {}
        rows = self.session.execute(
            select(MediaAssetModel.storage_key, MediaAssetModel.id).where(
                MediaAssetModel.restaurant_id == restaurant_id, MediaAssetModel.storage_key.in_(keys)
            )
        )
        return {row.storage_key: row.id for row in rows}

    def delete(self, asset: MediaAsset) -> None:
        model = self.session.scalar(
            select(MediaAssetModel).where(
                MediaAssetModel.id == asset.id, MediaAssetModel.restaurant_id == asset.restaurant_id
            )
        )
        if model is not None:
            self.session.delete(model)
            self.session.flush()
