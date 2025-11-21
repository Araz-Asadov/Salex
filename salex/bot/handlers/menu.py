# salex_backend/bot/handlers/menu.py
"""
Main menu handlers.
"""

from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.locales import get_text, LANG_EN, SUPPORTED_LANGUAGES
from salex.services.user_service import UserService

router = Router(name="menu")


def get_all_menu_button_texts() -> list[str]:
    """
    Get all possible menu button texts in all languages.
    
    Note: "add_product" and "accounts" are handled by their respective routers.

    :return: List of all possible button texts.
    """
    texts = []
    for lang in SUPPORTED_LANGUAGES:
        texts.extend([
            get_text(lang, "my_products"),
            get_text(lang, "packages"),
            get_text(lang, "help"),
            get_text(lang, "settings"),
        ])
    return texts


@router.message(F.text.in_(get_all_menu_button_texts()))
async def handle_main_menu(message: Message, session: AsyncSession) -> None:
    """
    Handle main menu button clicks.

    This is a placeholder - actual handlers will be implemented in separate modules.
    """
    user_service = UserService(session)
    telegram_id = message.from_user.id

    # Get user language
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Determine which button was clicked by comparing with all language variants
    # Note: "add_product" is handled by products router, "accounts" is handled by accounts router
    button_key = None
    for lang in SUPPORTED_LANGUAGES:
        if message.text == get_text(lang, "my_products"):
            button_key = "my_products"
            break
        elif message.text == get_text(lang, "packages"):
            button_key = "packages"
            break
        elif message.text == get_text(lang, "help"):
            button_key = "help"
            break
        elif message.text == get_text(lang, "settings"):
            button_key = "settings"
            break

    if button_key:
        text = get_text(language, button_key)
        await message.answer(f"{text} - Coming soon!")

