# salex_backend/bot/keyboards/menu.py
"""
Main menu keyboards.
"""

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

from salex.bot.locales import get_text


def get_main_menu_keyboard(language: str = "en") -> ReplyKeyboardMarkup:
    """
    Get main menu keyboard with localized text.

    :param language: Language code (az, en, ru).
    :return: ReplyKeyboardMarkup with main menu options.
    """
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=get_text(language, "add_product")),
                KeyboardButton(text=get_text(language, "my_products")),
            ],
            [
                KeyboardButton(text=get_text(language, "packages")),
                KeyboardButton(text=get_text(language, "accounts")),
            ],
            [
                KeyboardButton(text=get_text(language, "help")),
                KeyboardButton(text=get_text(language, "settings")),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder="Select an option",
    )
    return keyboard

