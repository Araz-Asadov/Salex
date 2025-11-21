# salex/bot/handlers/settings/change_language.py
"""
Change language handler.
"""

from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_language_selection_keyboard, get_settings_menu_keyboard
from salex.bot.locales import get_text, LANG_EN, SUPPORTED_LANGUAGES
from salex.bot.states.settings import SettingsStates
from salex.services.user_service import UserService

router = Router(name="change_language")


def get_all_change_language_button_texts() -> list[str]:
    """
    Get all possible change language button texts in all languages.

    :return: List of all possible button texts.
    """
    texts = []
    for lang in SUPPORTED_LANGUAGES:
        texts.append(get_text(lang, "change_language"))
    return texts


@router.message(F.text.in_(get_all_change_language_button_texts()), StateFilter(SettingsStates.menu))
async def handle_change_language(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle Change Language button click.

    - Show language selection keyboard
    """
    user_service = UserService(session)
    telegram_id = message.from_user.id

    # Get user language
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Get current language
    current_lang = await user_service.get_user_language(telegram_id)
    if current_lang is None:
        current_lang = LANG_EN

    # Map language codes to display names
    lang_names = {
        "az": "🇦🇿 Azərbaycan",
        "en": "🇬🇧 English",
        "ru": "🇷🇺 Русский",
    }

    # Show language selection
    lang_text = f"{get_text(language, 'choose_language')}\n"
    lang_text += f"{get_text(language, 'current_language')}: {lang_names.get(current_lang, current_lang)}"

    await message.answer(
        lang_text,
        reply_markup=get_language_selection_keyboard(language),
    )

    await state.set_state(SettingsStates.selecting_language)


@router.callback_query(F.data.startswith("settings_lang:"), StateFilter(SettingsStates.selecting_language))
async def handle_language_selection(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle language selection callback.

    - Update user language
    - Show confirmation
    - Reload settings menu
    """
    language_code = callback.data.split(":")[1]  # Extract "az", "en", or "ru"

    if language_code not in ["az", "en", "ru"]:
        await callback.answer("Invalid language", show_alert=True)
        return

    user_service = UserService(session)
    telegram_id = callback.from_user.id

    try:
        # Update user language
        await user_service.update_user_language(telegram_id, language_code)

        # Show confirmation
        confirm_text = get_text(language_code, "language_changed")
        await callback.message.edit_text(confirm_text)

        # Reload settings menu with new language
        settings_text = f"⚙️ {get_text(language_code, 'settings_title')}\n\n"
        settings_text += f"• {get_text(language_code, 'change_language')}\n"
        settings_text += f"• {get_text(language_code, 'notifications')}\n"
        settings_text += f"• {get_text(language_code, 'about_bot')}\n"

        await state.set_state(SettingsStates.menu)
        await callback.message.answer(
            settings_text,
            reply_markup=get_settings_menu_keyboard(language_code),
        )

        await callback.answer()
    except Exception as e:
        await callback.answer(f"Error: {str(e)}", show_alert=True)


@router.callback_query(F.data == "settings_back", StateFilter(SettingsStates.selecting_language))
async def handle_language_back(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle back button from language selection.

    - Return to settings menu
    """
    user_service = UserService(session)
    telegram_id = callback.from_user.id
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Return to settings menu
    await state.set_state(SettingsStates.menu)

    settings_text = f"⚙️ {get_text(language, 'settings_title')}\n\n"
    settings_text += f"• {get_text(language, 'change_language')}\n"
    settings_text += f"• {get_text(language, 'notifications')}\n"
    settings_text += f"• {get_text(language, 'about_bot')}\n"

    await callback.message.edit_text(settings_text)
    await callback.message.answer(
        settings_text,
        reply_markup=get_settings_menu_keyboard(language),
    )

    await callback.answer()
