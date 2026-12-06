from uuid import UUID

from sqlalchemy import exists, select

from app.domain.restaurants import Restaurant
from app.infrastructure.orm import RestaurantModel

from .base import SqlRepository, copy_to_model, to_entity, to_model


class SqlRestaurantRepository(SqlRepository):
    def add(self, restaurant: Restaurant) -> None:
        self.session.add(to_model(restaurant, RestaurantModel))
        self.session.flush()

    def get(self, restaurant_id: UUID) -> Restaurant | None:
        model = self.session.get(RestaurantModel, restaurant_id)
        return to_entity(model, Restaurant) if model else None

    def get_by_slug(self, slug: str) -> Restaurant | None:
        model = self.session.scalar(select(RestaurantModel).where(RestaurantModel.slug == slug))
        return to_entity(model, Restaurant) if model else None

    def slug_exists(self, slug: str) -> bool:
        return bool(self.session.scalar(select(exists().where(RestaurantModel.slug == slug))))

    def update(self, restaurant: Restaurant) -> None:
        model = self.session.get(RestaurantModel, restaurant.id)
        if model is None:  # pragma: no cover
            raise LookupError("restaurant not found")
        copy_to_model(restaurant, model)
        self.session.flush()
