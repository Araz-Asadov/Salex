# salex/bot/keyboards/settings_keyboards.py
"""
Settings keyboards.
"""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

from salex.bot.locales import get_text


def get_settings_menu_keyboard(language: str = "en") -> ReplyKeyboardMarkup:
    """
    Get settings menu keyboard.

    :param language: Language code.
    :return: ReplyKeyboardMarkup with settings options.
    """
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=get_text(language, "change_language")),
            ],
            [
                KeyboardButton(text=get_text(language, "notifications")),
            ],
            [
                KeyboardButton(text=get_text(language, "about_bot")),
            ],
            [
                KeyboardButton(text=get_text(language, "btn_back")),
            ],
            [
                KeyboardButton(text=get_text(language, "btn_home")),
            ],
        ],
        resize_keyboard=True,
    )
    return keyboard


def get_language_selection_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get language selection keyboard for settings.

    :param language: Language code.
    :return: InlineKeyboardMarkup with language options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🇦🇿 Azərbaycan",
                    callback_data="settings_lang:az",
                ),
                InlineKeyboardButton(
                    text="🇬🇧 English",
                    callback_data="settings_lang:en",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🇷🇺 Русский",
                    callback_data="settings_lang:ru",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=get_text(language, "btn_back"),
                    callback_data="settings_back",
                ),
            ],
        ]
    )
    return keyboard


def get_notifications_keyboard(language: str = "en", current_status: bool = False) -> InlineKeyboardMarkup:
    """
    Get notifications toggle keyboard.

    :param language: Language code.
    :param current_status: Current notification status.
    :return: InlineKeyboardMarkup with ON/OFF options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"✅ {get_text(language, 'notifications_on')}",
                    callback_data="settings_notif:on",
                ),
                InlineKeyboardButton(
                    text=f"❌ {get_text(language, 'notifications_off')}",
                    callback_data="settings_notif:off",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=get_text(language, "btn_back"),
                    callback_data="settings_back",
                ),
            ],
        ]
    )
    return keyboard


def get_about_keyboard(language: str = "en") -> ReplyKeyboardMarkup:
    """
    Get about page keyboard.

    :param language: Language code.
    :return: ReplyKeyboardMarkup with Back and Home buttons.
    """
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=get_text(language, "btn_back")),
                KeyboardButton(text=get_text(language, "btn_home")),
            ],
        ],
        resize_keyboard=True,
    )
    return keyboard
