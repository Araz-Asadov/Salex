# salex/bot/handlers/accounts/accounts_menu.py
"""
Accounts menu handler.
"""

from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_accounts_menu_keyboard, get_main_menu_keyboard
from salex.bot.locales import get_text, LANG_EN, SUPPORTED_LANGUAGES
from salex.services.user_service import UserService

router = Router(name="accounts_menu")


def get_all_accounts_button_texts() -> list[str]:
    """
    Get all possible accounts button texts in all languages.

    :return: List of all possible button texts.
    """
    texts = []
    for lang in SUPPORTED_LANGUAGES:
        texts.append(get_text(lang, "accounts"))
    return texts


@router.message(F.text.in_(get_all_accounts_button_texts()))
async def handle_accounts_button(message: Message, session: AsyncSession) -> None:
    """
    Handle Accounts button click from main menu.

    - Show accounts menu
    """
    user_service = UserService(session)
    telegram_id = message.from_user.id

    # Get user language
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Show accounts menu
    menu_text = get_text(language, "accounts_menu")
    await message.answer(
        menu_text,
        reply_markup=get_accounts_menu_keyboard(language),
    )


@router.message(F.text.in_([get_text(lang, "back") for lang in SUPPORTED_LANGUAGES]))
async def handle_back_button(message: Message, session: AsyncSession) -> None:
    """
    Handle Back button click in accounts menu.

    - Return to main menu
    """
    user_service = UserService(session)
    telegram_id = message.from_user.id

    # Get user language
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Return to main menu
    await message.answer(
        get_text(language, "main_menu"),
        reply_markup=get_main_menu_keyboard(language),
    )

