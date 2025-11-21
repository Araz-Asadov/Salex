# salex/bot/handlers/settings/change_platforms.py
"""
Change default platforms handler.
"""

from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_platforms_keyboard, get_settings_menu_keyboard
from salex.bot.locales import get_text, LANG_EN, SUPPORTED_LANGUAGES
from salex.bot.states.settings import SettingsStates
from salex.models.enums import Platform
from salex.services.user_service import UserService

router = Router(name="change_platforms")


def get_all_change_platforms_button_texts() -> list[str]:
    """
    Get all possible change platforms button texts in all languages.

    :return: List of all possible button texts.
    """
    texts = []
    for lang in SUPPORTED_LANGUAGES:
        texts.append(get_text(lang, "settings_platforms"))
    return texts


@router.message(F.text.in_(get_all_change_platforms_button_texts()), StateFilter(SettingsStates.viewing_menu))
async def handle_change_platforms(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle Change Platforms button click.

    - Show platforms selection keyboard
    """
    user_service = UserService(session)
    telegram_id = message.from_user.id
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Get current platforms
    current_platforms = await user_service.get_default_platforms(telegram_id)

    # Show platforms selection
    platforms_text = get_text(language, "settings_choose_platforms")
    await message.answer(
        platforms_text,
        reply_markup=get_platforms_keyboard(language, current_platforms),
    )

    await state.set_state(SettingsStates.selecting_platforms)


@router.callback_query(F.data.startswith("settings_platform:"), StateFilter(SettingsStates.selecting_platforms))
async def handle_platform_selection(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle platform selection callback.

    - Update default platforms
    - Show confirmation
    - Return to settings menu
    """
    choice = callback.data.split(":")[1]  # "tapaz", "lalafo", or "both"

    user_service = UserService(session)
    telegram_id = callback.from_user.id
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    try:
        # Determine platforms based on choice
        if choice == "both":
            platforms = [Platform.TAPAZ, Platform.LALAFO]
        elif choice == "tapaz":
            platforms = [Platform.TAPAZ]
        elif choice == "lalafo":
            platforms = [Platform.LALAFO]
        else:
            await callback.answer("Invalid platform selection", show_alert=True)
            return

        # Update default platforms
        await user_service.update_default_platforms(telegram_id, platforms)

        # Show confirmation
        confirm_text = get_text(language, "platforms_changed")
        await callback.message.edit_text(confirm_text)

        # Return to settings menu
        await state.set_state(SettingsStates.viewing_menu)

        settings_text = f"⚙️ {get_text(language, 'settings_title')}\n\n"
        settings_text += get_text(language, "settings_choose_language") + "\n"
        settings_text += get_text(language, "settings_choose_notifications") + "\n"
        settings_text += get_text(language, "settings_choose_platforms") + "\n"
        settings_text += get_text(language, "settings_package_status")

        await callback.message.answer(
            settings_text,
            reply_markup=get_settings_menu_keyboard(language),
        )

        await callback.answer()
    except Exception as e:
        await callback.answer(f"Error changing platforms: {str(e)}", show_alert=True)


@router.callback_query(F.data == "settings_back", StateFilter(SettingsStates.selecting_platforms))
async def handle_platforms_back(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle back button from platforms selection.

    - Return to settings menu
    """
    user_service = UserService(session)
    telegram_id = callback.from_user.id
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Return to settings menu
    await state.set_state(SettingsStates.viewing_menu)

    settings_text = f"⚙️ {get_text(language, 'settings_title')}\n\n"
    settings_text += get_text(language, "settings_choose_language") + "\n"
    settings_text += get_text(language, "settings_choose_notifications") + "\n"
    settings_text += get_text(language, "settings_choose_platforms") + "\n"
    settings_text += get_text(language, "settings_package_status")

    await callback.message.edit_text(settings_text)
    await callback.message.answer(
        settings_text,
        reply_markup=get_settings_menu_keyboard(language),
    )

    await callback.answer()

