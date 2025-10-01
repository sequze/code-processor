from .tasks import router as tasks_router
from fastapi import APIRouter
from core.config import settings
from .auth import router as auth_router

router = APIRouter(prefix=settings.api_prefix.prefix)

router.include_router(tasks_router, prefix=settings.api_prefix.tasks)
router.include_router(auth_router)