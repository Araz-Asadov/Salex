# salex/bot/handlers/accounts/delete_account.py
"""
Delete account handler.
"""

from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import (
    get_delete_platform_keyboard,
    get_delete_confirm_keyboard,
    get_accounts_menu_keyboard,
)
from salex.bot.locales import get_text, LANG_EN, SUPPORTED_LANGUAGES
from salex.bot.states.account import DeleteAccountStates
from salex.models.enums import Platform
from salex.services.account_service import AccountService
from salex.services.user_service import UserService

router = Router(name="delete_account")


def get_all_delete_account_button_texts() -> list[str]:
    """
    Get all possible delete account button texts in all languages.

    :return: List of all possible button texts.
    """
    texts = []
    for lang in SUPPORTED_LANGUAGES:
        texts.append(get_text(lang, "delete_account"))
    return texts


@router.message(F.text.in_(get_all_delete_account_button_texts()))
async def handle_delete_account(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle Delete Account button click.

    - Show platform selection for deletion
    """
    user_service = UserService(session)
    telegram_id = message.from_user.id

    # Get user language
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Show platform selection
    platform_text = get_text(language, "select_platform")
    await message.answer(
        platform_text,
        reply_markup=get_delete_platform_keyboard(language),
    )

    # Set state to selecting platform
    await state.set_state(DeleteAccountStates.selecting_platform)


@router.callback_query(
    F.data.startswith("acc_delete_platform:"), StateFilter(DeleteAccountStates.selecting_platform)
)
async def handle_delete_platform_selection(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle platform selection for deletion.

    - Save selected platform
    - Show confirmation
    """
    platform_code = callback.data.split(":")[1]  # Extract "tapaz" or "lalafo"

    if platform_code not in [Platform.TAPAZ, Platform.LALAFO]:
        await callback.answer("Invalid platform", show_alert=True)
        return

    user_service = UserService(session)
    telegram_id = callback.from_user.id

    # Get user language
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Save platform to state
    await state.update_data(platform=platform_code)

    # Get account info to show in confirmation
    user = await user_service.get_user_by_telegram_id(telegram_id)
    if user:
        account_service = AccountService(session)
        account = await account_service.get_user_account(user.id, platform_code)

        platform_name = get_text(language, "platform_tapaz" if platform_code == Platform.TAPAZ else "platform_lalafo")
        confirm_text = get_text(language, "delete_confirm") + "\n\n"
        if account:
            confirm_text += f"{get_text(language, 'select_platform')[:-1]}: {platform_name}\n"
            confirm_text += f"{get_text(language, 'enter_login')[:-1]}: {account.login}\n"
        else:
            confirm_text += f"{get_text(language, 'select_platform')[:-1]}: {platform_name}\n"
    else:
        confirm_text = get_text(language, "delete_confirm")

    await callback.message.edit_text(confirm_text)
    await callback.message.answer(
        confirm_text,
        reply_markup=get_delete_confirm_keyboard(language),
    )

    # Set state to confirming
    await state.set_state(DeleteAccountStates.confirming)
    await callback.answer()


@router.callback_query(F.data.startswith("acc_delete:"), StateFilter(DeleteAccountStates.confirming))
async def handle_delete_confirmation(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle delete confirmation.

    - Delete account using AccountService
    - Show result
    """
    choice = callback.data.split(":")[1]  # "yes" or "no"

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

    if choice == "no":
        # Cancel
        await callback.message.edit_text(get_text(language, "cancel"))
        await callback.message.answer(
            get_text(language, "accounts_menu"),
            reply_markup=get_accounts_menu_keyboard(language),
        )
        await state.clear()
        await callback.answer()
        return

    # Get state data
    data = await state.get_data()
    platform = data.get("platform")

    if not platform:
        await callback.answer("Missing platform data", show_alert=True)
        await state.clear()
        return

    # Delete account using AccountService
    account_service = AccountService(session)
    try:
        await account_service.disable_account(user.id, platform)

        # Show success message
        success_text = get_text(language, "account_deleted")
        await callback.message.edit_text(success_text)
        await callback.message.answer(
            get_text(language, "accounts_menu"),
            reply_markup=get_accounts_menu_keyboard(language),
        )

        await callback.answer()
    except Exception as e:
        # Handle errors gracefully
        error_text = f"Error deleting account: {str(e)}"
        await callback.message.edit_text(error_text)
        await callback.message.answer(
            get_text(language, "accounts_menu"),
            reply_markup=get_accounts_menu_keyboard(language),
        )
        await callback.answer()
    finally:
        await state.clear()


@router.callback_query(F.data == "acc_back", StateFilter(DeleteAccountStates.selecting_platform))
async def handle_delete_back_callback(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle back callback in delete flow.

    - Clear state
    - Return to accounts menu
    """
    user_service = UserService(session)
    telegram_id = callback.from_user.id

    # Get user language
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Clear state
    await state.clear()

    # Return to accounts menu
    await callback.message.edit_text(get_text(language, "accounts_menu"))
    await callback.message.answer(
        get_text(language, "accounts_menu"),
        reply_markup=get_accounts_menu_keyboard(language),
    )

    await callback.answer()

