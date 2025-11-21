# salex/bot/keyboards/__init__.py
"""
Keyboard builders for the Telegram bot.
"""

from .language import get_language_keyboard
from .menu import get_main_menu_keyboard
from .account import (
    get_platform_selection_keyboard as get_old_platform_keyboard,
    get_cancel_keyboard,
    get_confirm_keyboard as get_old_account_confirm_keyboard,
)
from .accounts_keyboards import (
    get_accounts_menu_keyboard,
    get_platform_selection_keyboard,
    get_account_confirm_keyboard,
    get_delete_confirm_keyboard,
    get_accounts_list_keyboard,
    get_delete_platform_keyboard,
)
from .my_products_keyboards import (
    get_products_list_keyboard,
    get_product_detail_keyboard,
    get_empty_products_keyboard,
)
from .packages_keyboards import (
    get_packages_menu_keyboard,
    get_premium_info_keyboard,
    get_payment_keyboard,
)
from .settings_keyboards import (
    get_settings_menu_keyboard,
    get_language_selection_keyboard,
    get_notifications_keyboard,
    get_platforms_keyboard,
    get_about_keyboard,
)
from .product_keyboards import (
    get_condition_keyboard,
    get_ai_description_choice_keyboard,
    get_ai_description_apply_keyboard,
    get_ai_price_choice_keyboard,
    get_ai_price_apply_keyboard,
    get_category_keyboard,
    get_images_complete_keyboard,
    get_confirm_keyboard,
    get_telegram_share_keyboard,
    get_final_keyboard,
)

__all__ = [
    "get_language_keyboard",
    "get_main_menu_keyboard",
    "get_platform_selection_keyboard",
    "get_cancel_keyboard",
    "get_account_confirm_keyboard",
    "get_accounts_menu_keyboard",
    "get_delete_confirm_keyboard",
    "get_accounts_list_keyboard",
    "get_delete_platform_keyboard",
    "get_condition_keyboard",
    "get_ai_description_choice_keyboard",
    "get_ai_description_apply_keyboard",
    "get_ai_price_choice_keyboard",
    "get_ai_price_apply_keyboard",
    "get_category_keyboard",
    "get_images_complete_keyboard",
    "get_confirm_keyboard",
    "get_telegram_share_keyboard",
    "get_final_keyboard",
    "get_products_list_keyboard",
    "get_product_detail_keyboard",
    "get_empty_products_keyboard",
    "get_packages_menu_keyboard",
    "get_premium_info_keyboard",
    "get_payment_keyboard",
    "get_settings_menu_keyboard",
    "get_language_selection_keyboard",
    "get_notifications_keyboard",
    "get_platforms_keyboard",
    "get_about_keyboard",
]

