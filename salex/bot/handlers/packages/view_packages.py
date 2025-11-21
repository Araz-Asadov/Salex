# salex/bot/handlers/packages/view_packages.py
"""
View packages handler.
"""

from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_premium_info_keyboard, get_packages_menu_keyboard, get_main_menu_keyboard
from salex.bot.locales import get_text, LANG_EN
from salex.bot.states.packages import PackageStates
from salex.services.user_service import UserService

router = Router(name="view_packages")


@router.callback_query(F.data == "package_view_premium", StateFilter(PackageStates.viewing_packages))
async def handle_view_premium_info(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle View Premium Info button.

    - Show detailed Premium package information
    """
    user_service = UserService(session)
    telegram_id = callback.from_user.id
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Format Premium info card
    premium_text = f"⭐ {get_text(language, 'premium_info_title')}\n\n"
    premium_text += f"{get_text(language, 'premium_benefits')}\n\n"
    
    # Daily limit
    premium_text += f"  ✅ {get_text(language, 'daily_limit')}: {get_text(language, 'daily_limit_unlimited')}\n"
    
    # AI features
    premium_text += f"  ✅ {get_text(language, 'ai_description')}\n"
    premium_text += f"  ✅ {get_text(language, 'ai_price')}\n"
    
    # Telegram share
    premium_text += f"  ✅ {get_text(language, 'telegram_share')}\n"

    # Update state
    await state.set_state(PackageStates.viewing_premium)

    await callback.message.edit_text(premium_text)
    await callback.message.answer(
        premium_text,
        reply_markup=get_premium_info_keyboard(language),
    )

    await callback.answer()


@router.callback_query(F.data == "package_back", StateFilter(PackageStates.viewing_premium))
async def handle_package_back(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle back button from premium info.

    - Return to packages menu
    """
    user_service = UserService(session)
    telegram_id = callback.from_user.id
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Get current package from state
    data = await state.get_data()
    current_package = data.get("current_package", {})
    is_premium = current_package.get("code") == "premium"

    # Return to packages menu
    await state.set_state(PackageStates.viewing_packages)

    # Rebuild package info message
    package_code = current_package.get("code", "basic")
    daily_limit = current_package.get("daily_limit")
    expires_at = current_package.get("expires_at")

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
    
    if daily_limit is None:
        package_text += f"  • {get_text(language, 'daily_limit')}: {get_text(language, 'daily_limit_unlimited')}\n"
    else:
        package_text += f"  • {get_text(language, 'daily_limit')}: {daily_limit}\n"
    
    if current_package.get("is_ai_enabled", False):
        package_text += f"  • {get_text(language, 'ai_description')}: ✅\n"
        package_text += f"  • {get_text(language, 'ai_price')}: ✅\n"
    else:
        package_text += f"  • {get_text(language, 'ai_description')}: ❌\n"
        package_text += f"  • {get_text(language, 'ai_price')}: ❌\n"
    
    if current_package.get("is_telegram_share_enabled", False):
        package_text += f"  • {get_text(language, 'telegram_share')}: ✅\n"
    else:
        package_text += f"  • {get_text(language, 'telegram_share')}: ❌\n"

    await callback.message.edit_text(package_text)
    await callback.message.answer(
        package_text,
        reply_markup=get_packages_menu_keyboard(language, is_premium),
    )

    await callback.answer()

