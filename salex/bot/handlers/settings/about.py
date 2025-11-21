# salex/bot/handlers/settings/about.py
"""
About bot handler.
"""

from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_about_keyboard, get_settings_menu_keyboard, get_main_menu_keyboard
from salex.bot.locales import get_text, LANG_EN, SUPPORTED_LANGUAGES
from salex.bot.states.settings import SettingsStates
from salex.services.user_service import UserService

router = Router(name="about")


def get_all_about_button_texts() -> list[str]:
    """
    Get all possible about button texts in all languages.

    :return: List of all possible button texts.
    """
    texts = []
    for lang in SUPPORTED_LANGUAGES:
        texts.append(get_text(lang, "about_bot"))
    return texts


@router.message(F.text.in_(get_all_about_button_texts()), StateFilter(SettingsStates.menu))
async def handle_about(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle About button click.

    - Show about information
    """
    user_service = UserService(session)
    telegram_id = message.from_user.id

    # Get user language
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Show about information
    about_text = f"ℹ️ {get_text(language, 'about_title')}\n\n"
    about_text += get_text(language, "about_description")

    await state.set_state(SettingsStates.about)
    await message.answer(
        about_text,
        reply_markup=get_about_keyboard(language),
    )


@router.message(F.text.in_([get_text(lang, "btn_back") for lang in SUPPORTED_LANGUAGES]), StateFilter(SettingsStates.about))
async def handle_about_back(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle Back button from about page.

    - Return to settings menu
    """
    user_service = UserService(session)
    telegram_id = message.from_user.id
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Return to settings menu
    await state.set_state(SettingsStates.menu)

    settings_text = f"⚙️ {get_text(language, 'settings_title')}\n\n"
    settings_text += f"• {get_text(language, 'change_language')}\n"
    settings_text += f"• {get_text(language, 'notifications')}\n"
    settings_text += f"• {get_text(language, 'about_bot')}\n"

    await message.answer(
        settings_text,
        reply_markup=get_settings_menu_keyboard(language),
    )


@router.message(F.text.in_([get_text(lang, "btn_home") for lang in SUPPORTED_LANGUAGES]), StateFilter(SettingsStates.about))
async def handle_about_home(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle Home button from about page.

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

