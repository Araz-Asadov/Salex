# salex/bot/keyboards/account.py
"""
Account management keyboards.
"""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

from salex.bot.locales import get_text
from salex.models.enums import Platform


def get_platform_selection_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get platform selection keyboard.

    :param language: Language code.
    :return: InlineKeyboardMarkup with platform options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text(language, "platform_tapaz"),
                    callback_data=f"account_platform:{Platform.TAPAZ}",
                ),
                InlineKeyboardButton(
                    text=get_text(language, "platform_lalafo"),
                    callback_data=f"account_platform:{Platform.LALAFO}",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=get_text(language, "back_to_menu"),
                    callback_data="account_cancel",
                ),
            ],
        ]
    )
    return keyboard


def get_cancel_keyboard(language: str = "en") -> ReplyKeyboardMarkup:
    """
    Get cancel keyboard for account flow.

    :param language: Language code.
    :return: ReplyKeyboardMarkup with cancel button.
    """
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=get_text(language, "back_to_menu")),
            ],
        ],
        resize_keyboard=True,
    )
    return keyboard


def get_confirm_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get confirmation keyboard.

    :param language: Language code.
    :return: InlineKeyboardMarkup with confirm/cancel options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Confirm" if language == "en" else "✅ Təsdiq" if language == "az" else "✅ Подтвердить",
                    callback_data="account_confirm",
                ),
                InlineKeyboardButton(
                    text="❌ Cancel" if language == "en" else "❌ Ləğv" if language == "az" else "❌ Отмена",
                    callback_data="account_cancel",
                ),
            ],
        ]
    )
    return keyboard

