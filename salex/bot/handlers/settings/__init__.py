# salex/bot/handlers/settings/__init__.py
"""
Settings handlers module.
"""

from .settings_menu import router as settings_menu_router
from .change_language import router as change_language_router
from .notifications import router as notifications_router
from .about import router as about_router

# Combine all routers
from aiogram import Router

router = Router(name="settings")
router.include_router(settings_menu_router)
router.include_router(change_language_router)
router.include_router(notifications_router)
router.include_router(about_router)

__all__ = ["router"]
