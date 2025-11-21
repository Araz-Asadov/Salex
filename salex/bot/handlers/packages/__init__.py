# salex/bot/handlers/packages/__init__.py
"""
Packages handlers module.
"""

from .packages_menu import router as packages_menu_router
from .view_packages import router as view_packages_router
from .upgrade_premium import router as upgrade_premium_router

# Combine all routers
from aiogram import Router

router = Router(name="packages")
router.include_router(packages_menu_router)
router.include_router(view_packages_router)
router.include_router(upgrade_premium_router)

__all__ = ["router"]

