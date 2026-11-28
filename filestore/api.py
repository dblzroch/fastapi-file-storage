"""Main API router assembly."""

from fastapi import APIRouter

from filestore.routes.auth import router as auth_router
from filestore.routes.files import router as files_router
from filestore.routes.users import router as users_router

api_router = APIRouter()

api_router.include_router(users_router, prefix="/users", tags=["users"])
api_router.include_router(files_router, prefix="/files", tags=["files"])
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
