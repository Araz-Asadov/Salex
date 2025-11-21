# salex/bot/handlers/settings/settings_menu.py
"""
Settings menu handler.
"""

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_settings_menu_keyboard, get_main_menu_keyboard
from salex.bot.locales import get_text, LANG_EN, SUPPORTED_LANGUAGES
from salex.bot.states.settings import SettingsStates
from salex.services.user_service import UserService

router = Router(name="settings_menu")


def get_all_settings_button_texts() -> list[str]:
    """
    Get all possible settings button texts in all languages.

    :return: List of all possible button texts.
    """
    texts = []
    for lang in SUPPORTED_LANGUAGES:
        texts.append(get_text(lang, "settings"))
    return texts


@router.message(Command("settings"))
@router.message(F.text.in_(get_all_settings_button_texts()))
async def handle_settings_button(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle Settings button click from main menu or /settings command.

    - Show settings menu
    """
    user_service = UserService(session)
    telegram_id = message.from_user.id

    # Get user language
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Show settings menu
    settings_text = f"⚙️ {get_text(language, 'settings_title')}\n\n"
    settings_text += f"• {get_text(language, 'change_language')}\n"
    settings_text += f"• {get_text(language, 'notifications')}\n"
    settings_text += f"• {get_text(language, 'about_bot')}\n"

    await state.set_state(SettingsStates.menu)
    await message.answer(
        settings_text,
        reply_markup=get_settings_menu_keyboard(language),
    )


@router.message(F.text.in_([get_text(lang, "btn_home") for lang in SUPPORTED_LANGUAGES]))
async def handle_settings_home(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle Home button click in settings menu.

    - Clear state
    - Return to main menu
    """
    user_service = UserService(session)
    telegram_id = message.from_user.id
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Clear state
    await state.clear()

    # Return to main menu
    await message.answer(
        get_text(language, "main_menu"),
        reply_markup=get_main_menu_keyboard(language),
    )
