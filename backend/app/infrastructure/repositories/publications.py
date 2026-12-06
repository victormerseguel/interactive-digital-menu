from __future__ import annotations

from collections import defaultdict
from uuid import UUID

from sqlalchemy import func, select

from app.domain.categories import Category
from app.domain.products import Product
from app.domain.publications import Publication, Slide
from app.infrastructure.orm import CategoryModel, ProductModel, PublicationModel, PublicationSlideModel

from .base import SqlRepository, copy_to_model, to_entity, to_model

_TENANT_FIXED = frozenset({"id", "created_at", "restaurant_id"})


class SqlPublicationRepository(SqlRepository):
    def add(self, publication: Publication) -> None:
        self.session.add(to_model(publication, PublicationModel))
        self.session.flush()

    def _model(
        self, restaurant_id: UUID, publication_id: UUID, *, lock: bool = False
    ) -> PublicationModel | None:
        stmt = select(PublicationModel).where(
            PublicationModel.id == publication_id, PublicationModel.restaurant_id == restaurant_id
        )
        if lock:
            stmt = stmt.with_for_update()
        return self.session.scalar(stmt)

    def get(self, restaurant_id: UUID, publication_id: UUID) -> Publication | None:
        model = self._model(restaurant_id, publication_id)
        return to_entity(model, Publication) if model else None

    def lock(self, restaurant_id: UUID, publication_id: UUID) -> Publication | None:
        model = self._model(restaurant_id, publication_id, lock=True)
        return to_entity(model, Publication) if model else None

    def get_for_product(self, restaurant_id: UUID, product_id: UUID) -> Publication | None:
        model = self.session.scalar(
            select(PublicationModel).where(
                PublicationModel.product_id == product_id, PublicationModel.restaurant_id == restaurant_id
            )
        )
        return to_entity(model, Publication) if model else None

    def list(self, restaurant_id: UUID) -> list[Publication]:
        rows = self.session.scalars(
            select(PublicationModel)
            .where(PublicationModel.restaurant_id == restaurant_id)
            .order_by(PublicationModel.display_order, PublicationModel.created_at, PublicationModel.id)
        )
        return [to_entity(m, Publication) for m in rows]

    def next_display_order(self, restaurant_id: UUID) -> int:
        current = self.session.scalar(
            select(func.max(PublicationModel.display_order)).where(
                PublicationModel.restaurant_id == restaurant_id
            )
        )
        return 0 if current is None else current + 1

    def update(self, publication: Publication) -> None:
        model = self._model(publication.restaurant_id, publication.id)
        if model is None:  # pragma: no cover
            raise LookupError("publication not found")
        copy_to_model(publication, model, exclude=_TENANT_FIXED | {"product_id"})
        self.session.flush()

    def delete(self, publication: Publication) -> None:
        model = self._model(publication.restaurant_id, publication.id)
        if model is not None:
            self.session.delete(model)
            self.session.flush()

    # Public menu ------------------------------------------------------------

    def _visible(self, restaurant_id: UUID):
        """Publications visible to consumers: publication, product and category active.

        The restaurant status is checked by the caller (an inactive restaurant has no public menu).
        """
        return (
            select(PublicationModel, ProductModel, CategoryModel)
            .join(
                ProductModel,
                (ProductModel.restaurant_id == PublicationModel.restaurant_id)
                & (ProductModel.id == PublicationModel.product_id),
            )
            .join(
                CategoryModel,
                (CategoryModel.restaurant_id == ProductModel.restaurant_id)
                & (CategoryModel.id == ProductModel.category_id),
            )
            .where(
                PublicationModel.restaurant_id == restaurant_id,
                PublicationModel.is_active.is_(True),
                ProductModel.is_active.is_(True),
                CategoryModel.is_active.is_(True),
            )
        )

    def list_visible(
        self, restaurant_id: UUID, *, category_id: UUID | None, offset: int, limit: int
    ) -> tuple[list[tuple[Publication, Product, Category]], int]:
        stmt = self._visible(restaurant_id)
        if category_id is not None:
            stmt = stmt.where(CategoryModel.id == category_id)
        total = self.session.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        rows = self.session.execute(
            stmt.order_by(PublicationModel.display_order, PublicationModel.created_at, PublicationModel.id)
            .offset(offset)
            .limit(limit)
        )
        items = [
            (to_entity(pub, Publication), to_entity(product, Product), to_entity(category, Category))
            for pub, product, category in rows
        ]
        return items, int(total)

    def visible_categories(self, restaurant_id: UUID) -> list[Category]:
        """Active categories that have at least one visible publication, in menu order."""
        visible_ids = self._visible(restaurant_id).with_only_columns(CategoryModel.id).distinct().subquery()
        rows = self.session.scalars(
            select(CategoryModel)
            .where(
                CategoryModel.restaurant_id == restaurant_id, CategoryModel.id.in_(select(visible_ids.c.id))
            )
            .order_by(CategoryModel.display_order, CategoryModel.name)
        )
        return [to_entity(m, Category) for m in rows]

    # Slides -----------------------------------------------------------------

    def list_slides(self, restaurant_id: UUID, publication_id: UUID) -> list[Slide]:
        return self.slides_for(restaurant_id, [publication_id]).get(publication_id, [])

    def slides_for(self, restaurant_id: UUID, publication_ids: list[UUID]) -> dict[UUID, list[Slide]]:
        if not publication_ids:
            return {}
        rows = self.session.scalars(
            select(PublicationSlideModel)
            .where(
                PublicationSlideModel.restaurant_id == restaurant_id,
                PublicationSlideModel.publication_id.in_(publication_ids),
            )
            .order_by(PublicationSlideModel.publication_id, PublicationSlideModel.display_order)
        )
        grouped: dict[UUID, list[Slide]] = defaultdict(list)
        for model in rows:
            grouped[model.publication_id].append(to_entity(model, Slide))
        return dict(grouped)

    def add_slide(self, slide: Slide) -> None:
        self.session.add(to_model(slide, PublicationSlideModel))
        self.session.flush()

    def _slide_model(self, slide: Slide) -> PublicationSlideModel | None:
        return self.session.scalar(
            select(PublicationSlideModel).where(
                PublicationSlideModel.id == slide.id,
                PublicationSlideModel.restaurant_id == slide.restaurant_id,
            )
        )

    def update_slide(self, slide: Slide) -> None:
        model = self._slide_model(slide)
        if model is None:  # pragma: no cover
            raise LookupError("slide not found")
        copy_to_model(slide, model, exclude=_TENANT_FIXED | {"publication_id"})
        self.session.flush()

    def delete_slide(self, slide: Slide) -> None:
        model = self._slide_model(slide)
        if model is not None:
            self.session.delete(model)
            self.session.flush()
