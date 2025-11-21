# salex/bot/handlers/accounts/__init__.py
"""
Account management handlers module.
"""

from .accounts_menu import router as accounts_menu_router
from .add_account_fsm import router as add_account_router
from .view_accounts import router as view_accounts_router
from .delete_account import router as delete_account_router

# Combine all routers
from aiogram import Router

router = Router(name="accounts")
router.include_router(accounts_menu_router)
router.include_router(add_account_router)
router.include_router(view_accounts_router)
router.include_router(delete_account_router)

__all__ = ["router"]

