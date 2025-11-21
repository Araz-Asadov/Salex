# salex/bot/keyboards/accounts_keyboards.py
"""
Account management keyboards.
"""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

from salex.bot.locales import get_text
from salex.models.enums import Platform


def get_accounts_menu_keyboard(language: str = "en") -> ReplyKeyboardMarkup:
    """
    Get accounts menu keyboard.

    :param language: Language code.
    :return: ReplyKeyboardMarkup with accounts menu options.
    """
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=get_text(language, "add_account")),
            ],
            [
                KeyboardButton(text=get_text(language, "view_accounts")),
            ],
            [
                KeyboardButton(text=get_text(language, "delete_account")),
            ],
            [
                KeyboardButton(text=get_text(language, "back")),
            ],
        ],
        resize_keyboard=True,
    )
    return keyboard


def get_platform_selection_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get platform selection keyboard for accounts.

    :param language: Language code.
    :return: InlineKeyboardMarkup with platform options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text(language, "platform_tapaz"),
                    callback_data=f"acc_platform:{Platform.TAPAZ}",
                ),
                InlineKeyboardButton(
                    text=get_text(language, "platform_lalafo"),
                    callback_data=f"acc_platform:{Platform.LALAFO}",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=get_text(language, "back"),
                    callback_data="acc_back",
                ),
            ],
        ]
    )
    return keyboard


def get_account_confirm_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get account confirmation keyboard.

    :param language: Language code.
    :return: InlineKeyboardMarkup with confirm/cancel options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✔ " + get_text(language, "confirm"),
                    callback_data="acc_confirm:yes",
                ),
                InlineKeyboardButton(
                    text="❌ " + get_text(language, "cancel"),
                    callback_data="acc_confirm:no",
                ),
            ],
        ]
    )
    return keyboard


def get_delete_confirm_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get delete confirmation keyboard.

    :param language: Language code.
    :return: InlineKeyboardMarkup with delete/cancel options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text(language, "delete"),
                    callback_data="acc_delete:yes",
                ),
                InlineKeyboardButton(
                    text=get_text(language, "cancel"),
                    callback_data="acc_delete:no",
                ),
            ],
        ]
    )
    return keyboard


def get_accounts_list_keyboard(accounts_data: list, language: str = "en") -> InlineKeyboardMarkup:
    """
    Get accounts list keyboard (for navigation if needed).

    :param accounts_data: List of account data.
    :param language: Language code.
    :return: InlineKeyboardMarkup with account options.
    """
    buttons = []
    for acc in accounts_data:
        platform = acc.get("platform", "")
        platform_name = get_text(language, "platform_tapaz" if platform == Platform.TAPAZ else "platform_lalafo")
        buttons.append([
            InlineKeyboardButton(
                text=f"{platform_name} - {acc.get('login', 'N/A')}",
                callback_data=f"acc_view:{platform}",
            )
        ])
    
    buttons.append([
        InlineKeyboardButton(
            text=get_text(language, "back"),
            callback_data="acc_back",
        )
    ])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    return keyboard


def get_delete_platform_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get platform selection keyboard for deletion.

    :param language: Language code.
    :return: InlineKeyboardMarkup with platform options for deletion.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text(language, "platform_tapaz"),
                    callback_data=f"acc_delete_platform:{Platform.TAPAZ}",
                ),
                InlineKeyboardButton(
                    text=get_text(language, "platform_lalafo"),
                    callback_data=f"acc_delete_platform:{Platform.LALAFO}",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=get_text(language, "back"),
                    callback_data="acc_back",
                ),
            ],
        ]
    )
    return keyboard

