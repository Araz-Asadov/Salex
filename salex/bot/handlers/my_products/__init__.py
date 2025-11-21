# salex/bot/handlers/my_products/__init__.py
"""
My Products handlers module.
"""

from .my_products_menu import router as my_products_menu_router
from .view_products_list import router as view_products_list_router
from .view_product_detail import router as view_product_detail_router

# Combine all routers
from aiogram import Router

router = Router(name="my_products")
router.include_router(my_products_menu_router)
router.include_router(view_products_list_router)
router.include_router(view_product_detail_router)

__all__ = ["router"]

