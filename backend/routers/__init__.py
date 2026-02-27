from fastapi import APIRouter

from .auth import router as auth_router
from .documents import router as documents_router
from .reports import router as reports_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(documents_router)
api_router.include_router(reports_router)

__all__ = ["api_router"]
