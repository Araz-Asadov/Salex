# salex_backend/bot/keyboards/language.py
"""
Language selection keyboards.
"""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def get_language_keyboard() -> InlineKeyboardMarkup:
    """
    Get language selection keyboard.

    :return: InlineKeyboardMarkup with language options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇦🇿 Azərbaycan", callback_data="lang:az"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
            ],
            [
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
            ],
        ]
    )
    return keyboard

