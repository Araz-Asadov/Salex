# salex/bot/keyboards/packages_keyboards.py
"""
Packages keyboards.
"""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

from salex.bot.locales import get_text


def get_packages_menu_keyboard(language: str = "en", is_premium: bool = False) -> InlineKeyboardMarkup:
    """
    Get packages menu keyboard.

    :param language: Language code.
    :param is_premium: Whether user already has Premium.
    :return: InlineKeyboardMarkup with package options.
    """
    buttons = []
    
    if not is_premium:
        # Show Premium info and upgrade options for Basic users
        buttons.append([
            InlineKeyboardButton(
                text=get_text(language, "view_premium_info"),
                callback_data="package_view_premium",
            )
        ])
        buttons.append([
            InlineKeyboardButton(
                text=get_text(language, "upgrade_to_premium"),
                callback_data="package_upgrade_premium",
            )
        ])
    
    buttons.append([
        InlineKeyboardButton(
            text=get_text(language, "btn_home"),
            callback_data="package_home",
        )
    ])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    return keyboard


def get_premium_info_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get premium info keyboard.

    :param language: Language code.
    :return: InlineKeyboardMarkup with buy/back options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text(language, "buy_premium"),
                    callback_data="package_buy_premium",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=get_text(language, "btn_back"),
                    callback_data="package_back",
                ),
                InlineKeyboardButton(
                    text=get_text(language, "btn_home"),
                    callback_data="package_home",
                ),
            ],
        ]
    )
    return keyboard


def get_payment_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get payment keyboard (mock payment).

    :param language: Language code.
    :return: InlineKeyboardMarkup with payment/cancel options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text(language, "make_payment"),
                    callback_data="package_payment_confirm",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=get_text(language, "cancel"),
                    callback_data="package_payment_cancel",
                ),
            ],
        ]
    )
    return keyboard

