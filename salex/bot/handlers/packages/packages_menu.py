# salex/bot/handlers/packages/packages_menu.py
"""
Packages menu handler.
"""

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_packages_menu_keyboard, get_main_menu_keyboard
from salex.bot.locales import get_text, LANG_EN, SUPPORTED_LANGUAGES
from salex.bot.states.packages import PackageStates
from salex.services.package_service import PackageService
from salex.services.user_service import UserService

router = Router(name="packages_menu")


def get_all_packages_button_texts() -> list[str]:
    """
    Get all possible packages button texts in all languages.

    :return: List of all possible button texts.
    """
    texts = []
    for lang in SUPPORTED_LANGUAGES:
        texts.append(get_text(lang, "packages"))
    return texts


@router.message(F.text.in_(get_all_packages_button_texts()))
async def handle_packages_button(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle Packages button click from main menu.

    - Show current package info
    - Show package menu
    """
    user_service = UserService(session)
    telegram_id = message.from_user.id

    # Get user to get user_id
    user = await user_service.get_user_by_telegram_id(telegram_id)
    if user is None:
        await message.answer("User not found")
        return

    # Get user language
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Get PackageService
    package_service = PackageService(session)

    # Get active package
    try:
        package = await package_service.get_active_package(user.id)
        
        # If no package found, default to Basic
        if package is None:
            package = {
                "code": "basic",
                "daily_limit": 2,
                "is_ai_enabled": False,
                "is_telegram_share_enabled": False,
                "expires_at": None,
            }

        package_code = package.get("code", "basic")
        is_premium = package_code == "premium"
        daily_limit = package.get("daily_limit")
        expires_at = package.get("expires_at")

        # Format package info message
        package_text = f"💎 {get_text(language, 'packages_title')}\n\n"
        package_text += f"{get_text(language, 'current_package')}: "
        
        if is_premium:
            package_text += f"⭐ {get_text(language, 'package_premium')}\n"
            if expires_at:
                if hasattr(expires_at, "strftime"):
                    expires_str = expires_at.strftime("%Y-%m-%d %H:%M")
                else:
                    expires_str = str(expires_at)[:16]
                package_text += f"{get_text(language, 'package_expires')}: {expires_str}\n"
        else:
            package_text += f"{get_text(language, 'package_basic')}\n"

        package_text += f"\n{get_text(language, 'package_features')}:\n"
        
        # Daily limit
        if daily_limit is None:
            package_text += f"  • {get_text(language, 'daily_limit')}: {get_text(language, 'daily_limit_unlimited')}\n"
        else:
            package_text += f"  • {get_text(language, 'daily_limit')}: {daily_limit}\n"
        
        # AI features
        if package.get("is_ai_enabled", False):
            package_text += f"  • {get_text(language, 'ai_description')}: ✅\n"
            package_text += f"  • {get_text(language, 'ai_price')}: ✅\n"
        else:
            package_text += f"  • {get_text(language, 'ai_description')}: ❌\n"
            package_text += f"  • {get_text(language, 'ai_price')}: ❌\n"
        
        # Telegram share
        if package.get("is_telegram_share_enabled", False):
            package_text += f"  • {get_text(language, 'telegram_share')}: ✅\n"
        else:
            package_text += f"  • {get_text(language, 'telegram_share')}: ❌\n"

        # Save package info to state
        await state.update_data(current_package=package)
        await state.set_state(PackageStates.viewing_packages)

        await message.answer(
            package_text,
            reply_markup=get_packages_menu_keyboard(language, is_premium),
        )
    except Exception as e:
        await message.answer(f"Error loading package: {str(e)}")


@router.callback_query(F.data == "package_home")
async def handle_package_home(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle home button from packages menu.

    - Clear state
    - Return to main menu
    """
    user_service = UserService(session)
    telegram_id = callback.from_user.id
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Clear state
    await state.clear()

    # Return to main menu
    await callback.message.edit_text(get_text(language, "main_menu"))
    await callback.message.answer(
        get_text(language, "main_menu"),
        reply_markup=get_main_menu_keyboard(language),
    )

    await callback.answer()

