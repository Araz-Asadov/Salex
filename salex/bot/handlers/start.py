# salex/bot/handlers/start.py
"""
Start command and language selection handlers.
"""

from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_language_keyboard, get_main_menu_keyboard
from salex.bot.locales import get_text, LANG_EN
from salex.services.user_service import UserService

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession) -> None:
    """
    Handle /start command.

    - Get or create user
    - Check if language is already set
    - Show language selection or main menu
    """
    user_service = UserService(session)
    telegram_id = message.from_user.id

    # Get or create user
    await user_service.get_or_create_user(
        telegram_id=telegram_id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name,
        language_code=message.from_user.language_code,
    )

    # Check if language is already set
    current_language = await user_service.get_user_language(telegram_id)

    if current_language is None:
        # Show language selection
        # Use English as default for welcome message
        welcome_text = get_text(LANG_EN, "welcome")
        await message.answer(
            welcome_text,
            reply_markup=get_language_keyboard(),
        )
    else:
        # Show main menu
        menu_text = get_text(current_language, "main_menu")
        await message.answer(
            menu_text,
            reply_markup=get_main_menu_keyboard(current_language),
        )


@router.callback_query(F.data.startswith("lang:"))
async def process_language_selection(
    callback: CallbackQuery, session: AsyncSession
) -> None:
    """
    Handle language selection callback.

    - Extract language code from callback data
    - Save language to UserSettings
    - Show main menu
    """
    language_code = callback.data.split(":")[1]  # Extract "az", "en", or "ru"

    if language_code not in ["az", "en", "ru"]:
        await callback.answer("Invalid language selection", show_alert=True)
        return

    user_service = UserService(session)
    telegram_id = callback.from_user.id

    # Update user language
    await user_service.update_user_language(telegram_id, language_code)

    # Show confirmation and main menu
    confirmation_text = get_text(language_code, "language_selected")
    menu_text = get_text(language_code, "main_menu")

    await callback.message.edit_text(confirmation_text)
    await callback.message.answer(
        menu_text,
        reply_markup=get_main_menu_keyboard(language_code),
    )

    await callback.answer()

