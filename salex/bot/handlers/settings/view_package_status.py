# salex/bot/handlers/settings/view_package_status.py
"""
View package status handler.
"""

from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_settings_menu_keyboard
from salex.bot.locales import get_text, LANG_EN, SUPPORTED_LANGUAGES
from salex.bot.states.settings import SettingsStates
from salex.services.package_service import PackageService
from salex.services.user_service import UserService

router = Router(name="view_package_status")


def get_all_package_status_button_texts() -> list[str]:
    """
    Get all possible package status button texts in all languages.

    :return: List of all possible button texts.
    """
    texts = []
    for lang in SUPPORTED_LANGUAGES:
        texts.append(get_text(lang, "settings_package_status"))
    return texts


@router.message(F.text.in_(get_all_package_status_button_texts()), StateFilter(SettingsStates.viewing_menu))
async def handle_view_package_status(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle View Package Status button click.

    - Show current package information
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

    try:
        # Get active package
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

        # Format package status message
        status_text = f"💎 {get_text(language, 'settings_package_status')}\n\n"
        status_text += f"{get_text(language, 'current_package')}: "
        
        if is_premium:
            status_text += f"⭐ {get_text(language, 'package_premium')}\n"
            if expires_at:
                if hasattr(expires_at, "strftime"):
                    expires_str = expires_at.strftime("%Y-%m-%d %H:%M")
                else:
                    expires_str = str(expires_at)[:16]
                status_text += f"{get_text(language, 'package_expires')}: {expires_str}\n"
        else:
            status_text += f"{get_text(language, 'package_basic')}\n"

        status_text += f"\n{get_text(language, 'package_features')}:\n"
        
        # Daily limit
        if daily_limit is None:
            status_text += f"  • {get_text(language, 'daily_limit')}: {get_text(language, 'daily_limit_unlimited')}\n"
        else:
            status_text += f"  • {get_text(language, 'daily_limit')}: {daily_limit}\n"
        
        # AI features
        if package.get("is_ai_enabled", False):
            status_text += f"  • {get_text(language, 'ai_description')}: ✅\n"
            status_text += f"  • {get_text(language, 'ai_price')}: ✅\n"
        else:
            status_text += f"  • {get_text(language, 'ai_description')}: ❌\n"
            status_text += f"  • {get_text(language, 'ai_price')}: ❌\n"
        
        # Telegram share
        if package.get("is_telegram_share_enabled", False):
            status_text += f"  • {get_text(language, 'telegram_share')}: ✅\n"
        else:
            status_text += f"  • {get_text(language, 'telegram_share')}: ❌\n"

        await message.answer(
            status_text,
            reply_markup=get_settings_menu_keyboard(language),
        )
    except Exception as e:
        await message.answer(f"Error loading package status: {str(e)}")

"""
View package status handler.
"""

from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_settings_menu_keyboard
from salex.bot.locales import get_text, LANG_EN, SUPPORTED_LANGUAGES
from salex.bot.states.settings import SettingsStates
from salex.services.package_service import PackageService
from salex.services.user_service import UserService

router = Router(name="view_package_status")


def get_all_package_status_button_texts() -> list[str]:
    """
    Get all possible package status button texts in all languages.

    :return: List of all possible button texts.
    """
    texts = []
    for lang in SUPPORTED_LANGUAGES:
        texts.append(get_text(lang, "settings_package_status"))
    return texts


@router.message(F.text.in_(get_all_package_status_button_texts()), StateFilter(SettingsStates.viewing_menu))
async def handle_view_package_status(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle View Package Status button click.

    - Show current package information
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

    try:
        # Get active package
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

        # Format package status message
        status_text = f"💎 {get_text(language, 'settings_package_status')}\n\n"
        status_text += f"{get_text(language, 'current_package')}: "

        if is_premium:
            status_text += f"⭐ {get_text(language, 'package_premium')}\n"
            if expires_at:
                if hasattr(expires_at, "strftime"):
                    expires_str = expires_at.strftime("%Y-%m-%d %H:%M")
                else:
                    expires_str = str(expires_at)[:16]
                status_text += f"{get_text(language, 'package_expires')}: {expires_str}\n"
        else:
            status_text += f"{get_text(language, 'package_basic')}\n"

        status_text += f"\n{get_text(language, 'package_features')}:\n"

        # Daily limit
        if daily_limit is None:
            status_text += f"  • {get_text(language, 'daily_limit')}: {get_text(language, 'daily_limit_unlimited')}\n"
        else:
            status_text += f"  • {get_text(language, 'daily_limit')}: {daily_limit}\n"

        # AI features
        if package.get("is_ai_enabled", False):
            status_text += f"  • {get_text(language, 'ai_description')}: ✅\n"
            status_text += f"  • {get_text(language, 'ai_price')}: ✅\n"
        else:
            status_text += f"  • {get_text(language, 'ai_description')}: ❌\n"
            status_text += f"  • {get_text(language, 'ai_price')}: ❌\n"

        # Telegram share
        if package.get("is_telegram_share_enabled", False):
            status_text += f"  • {get_text(language, 'telegram_share')}: ✅\n"
        else:
            status_text += f"  • {get_text(language, 'telegram_share')}: ❌\n"

        await message.answer(
            status_text,
            reply_markup=get_settings_menu_keyboard(language),
        )
    except Exception as e:
        await message.answer(f"Error loading package status: {str(e)}")


