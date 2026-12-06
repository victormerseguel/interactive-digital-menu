from fastapi import APIRouter

from . import auth, categories, health, media, products, public, publications, restaurant, users

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(restaurant.router)
api_router.include_router(users.router)
api_router.include_router(categories.router)
api_router.include_router(products.router)
api_router.include_router(media.router)
api_router.include_router(publications.router)
api_router.include_router(public.router)
