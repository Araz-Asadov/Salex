# salex/bot/handlers/packages/upgrade_premium.py
"""
Upgrade to Premium handler.
"""

from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_payment_keyboard, get_main_menu_keyboard
from salex.bot.locales import get_text, LANG_EN
from salex.bot.states.packages import PackageStates
from salex.services.package_service import PackageService
from salex.services.user_service import UserService

router = Router(name="upgrade_premium")


@router.callback_query(F.data == "package_upgrade_premium", StateFilter(PackageStates.viewing_packages))
@router.callback_query(F.data == "package_buy_premium", StateFilter(PackageStates.viewing_premium))
async def handle_upgrade_premium(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle Upgrade to Premium / Buy Premium button.

    - Show payment placeholder
    - Enter upgrading state
    """
    user_service = UserService(session)
    telegram_id = callback.from_user.id
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Show payment placeholder
    payment_text = get_text(language, "payment_placeholder")

    # Update state
    await state.set_state(PackageStates.upgrading_premium)

    await callback.message.edit_text(payment_text)
    await callback.message.answer(
        payment_text,
        reply_markup=get_payment_keyboard(language),
    )

    await callback.answer()


@router.callback_query(F.data == "package_payment_confirm", StateFilter(PackageStates.upgrading_premium))
async def handle_payment_confirm(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle payment confirmation (mock).

    - Call PackageService.assign_package()
    - Show success message
    - Return to main menu
    """
    user_service = UserService(session)
    telegram_id = callback.from_user.id

    # Get user to get user_id
    user = await user_service.get_user_by_telegram_id(telegram_id)
    if user is None:
        await callback.answer("User not found", show_alert=True)
        await state.clear()
        return

    # Get user language
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Get PackageService
    package_service = PackageService(session)

    try:
        # Assign Premium package (mock payment - no expiration for now)
        await package_service.assign_package(
            user_id=user.id,
            package_code="premium",
            expires_at=None,  # In real implementation, set expiration date
        )

        # Show success message
        success_text = get_text(language, "payment_success")
        await callback.message.edit_text(success_text)
        await callback.message.answer(
            get_text(language, "main_menu"),
            reply_markup=get_main_menu_keyboard(language),
        )

        await callback.answer()
    except Exception as e:
        # Handle errors gracefully
        error_text = f"Error upgrading package: {str(e)}"
        await callback.message.edit_text(error_text)
        await callback.message.answer(
            get_text(language, "main_menu"),
            reply_markup=get_main_menu_keyboard(language),
        )
        await callback.answer()
    finally:
        await state.clear()


@router.callback_query(F.data == "package_payment_cancel", StateFilter(PackageStates.upgrading_premium))
async def handle_payment_cancel(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle payment cancellation.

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

    from salex.bot.keyboards import get_packages_menu_keyboard
    await callback.message.edit_text(package_text)
    await callback.message.answer(
        package_text,
        reply_markup=get_packages_menu_keyboard(language, is_premium),
    )

    await callback.answer()

