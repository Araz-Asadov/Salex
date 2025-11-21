# salex/bot/states/__init__.py
"""
FSM state groups for the bot.
"""

from .account import AccountStates, DeleteAccountStates
from .product import AddProductState
from .my_products import MyProductsStates
from .packages import PackageStates
from .settings import SettingsStates

__all__ = ["AccountStates", "DeleteAccountStates", "AddProductState", "MyProductsStates", "PackageStates", "SettingsStates"]

