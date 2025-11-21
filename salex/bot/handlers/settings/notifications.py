# salex/bot/handlers/settings/notifications.py
"""
Notifications handler.
"""

from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_notifications_keyboard, get_settings_menu_keyboard
from salex.bot.locales import get_text, LANG_EN, SUPPORTED_LANGUAGES
from salex.bot.states.settings import SettingsStates
from salex.services.user_service import UserService

router = Router(name="notifications")


def get_all_notifications_button_texts() -> list[str]:
    """
    Get all possible notifications button texts in all languages.

    :return: List of all possible button texts.
    """
    texts = []
    for lang in SUPPORTED_LANGUAGES:
        texts.append(get_text(lang, "notifications"))
    return texts


@router.message(F.text.in_(get_all_notifications_button_texts()), StateFilter(SettingsStates.menu))
async def handle_notifications(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle Notifications button click.

    - Show notifications toggle keyboard
    """
    user_service = UserService(session)
    telegram_id = message.from_user.id

    # Get user language
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Get current notification status
    current_status = await user_service.get_notifications(telegram_id)

    # Show notifications selection
    notif_text = get_text(language, "notifications")
    if current_status:
        notif_text += f": {get_text(language, 'notifications_enabled')}"
    else:
        notif_text += f": {get_text(language, 'notifications_disabled')}"

    await message.answer(
        notif_text,
        reply_markup=get_notifications_keyboard(language, current_status),
    )

    await state.set_state(SettingsStates.notifications)


@router.callback_query(F.data.startswith("settings_notif:"), StateFilter(SettingsStates.notifications))
async def handle_notification_toggle(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle notification toggle callback.

    - Update notification settings
    - Show confirmation
    - Return to settings menu
    """
    choice = callback.data.split(":")[1]  # "on" or "off"
    enabled = choice == "on"

    user_service = UserService(session)
    telegram_id = callback.from_user.id

    # Get user language
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    try:
        # Update notifications
        await user_service.update_notifications(telegram_id, enabled)

        # Show confirmation
        if enabled:
            confirm_text = get_text(language, "notifications_enabled")
        else:
            confirm_text = get_text(language, "notifications_disabled")
        
        await callback.message.edit_text(confirm_text)

        # Return to settings menu
        await state.set_state(SettingsStates.menu)

        settings_text = f"⚙️ {get_text(language, 'settings_title')}\n\n"
        settings_text += f"• {get_text(language, 'change_language')}\n"
        settings_text += f"• {get_text(language, 'notifications')}\n"
        settings_text += f"• {get_text(language, 'about_bot')}\n"

        await callback.message.answer(
            settings_text,
            reply_markup=get_settings_menu_keyboard(language),
        )

        await callback.answer()
    except Exception as e:
        await callback.answer(f"Error: {str(e)}", show_alert=True)


@router.callback_query(F.data == "settings_back", StateFilter(SettingsStates.notifications))
async def handle_notifications_back(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle back button from notifications selection.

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

