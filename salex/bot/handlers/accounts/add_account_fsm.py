# salex/bot/handlers/accounts/add_account_fsm.py
"""
Add account FSM handler.
"""

from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import (
    get_platform_selection_keyboard,
    get_account_confirm_keyboard,
    get_accounts_menu_keyboard,
    get_main_menu_keyboard,
)
from salex.bot.locales import get_text, LANG_EN
from salex.bot.states.account import AccountStates
from salex.models.enums import Platform
from salex.services.account_service import AccountService
from salex.services.user_service import UserService

router = Router(name="add_account_fsm")


def get_all_add_account_button_texts() -> list[str]:
    """
    Get all possible add account button texts in all languages.

    :return: List of all possible button texts.
    """
    from salex.bot.locales import SUPPORTED_LANGUAGES
    texts = []
    for lang in SUPPORTED_LANGUAGES:
        texts.append(get_text(lang, "add_account"))
    return texts


@router.message(F.text.in_(get_all_add_account_button_texts()))
async def handle_add_account(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle Add Account button click.

    - Show platform selection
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
        reply_markup=get_platform_selection_keyboard(language),
    )

    # Set state to selecting platform
    await state.set_state(AccountStates.selecting_platform)


@router.callback_query(F.data.startswith("acc_platform:"), StateFilter(AccountStates.selecting_platform))
async def handle_platform_selection(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle platform selection callback.

    - Save selected platform
    - Ask for login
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

    # Ask for login
    login_text = get_text(language, "enter_login")
    await callback.message.edit_text(login_text)
    await callback.message.answer(login_text)

    # Set state to entering login
    await state.set_state(AccountStates.entering_login)
    await callback.answer()


@router.message(StateFilter(AccountStates.entering_login))
async def handle_login_input(
    message: Message, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle login input.

    - Save login
    - Ask for password
    """
    login = message.text.strip()

    if not login:
        await message.answer("Please enter a valid login.")
        return

    user_service = UserService(session)
    telegram_id = message.from_user.id
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Save login to state
    await state.update_data(login=login)

    # Ask for password
    password_text = get_text(language, "enter_password")
    await message.answer(password_text)

    # Set state to entering password
    await state.set_state(AccountStates.entering_password)


@router.message(StateFilter(AccountStates.entering_password))
async def handle_password_input(
    message: Message, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle password input.

    - Save password
    - Show confirmation
    """
    password = message.text.strip()

    if not password:
        await message.answer("Please enter a valid password.")
        return

    user_service = UserService(session)
    telegram_id = message.from_user.id
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN

    # Get state data
    data = await state.get_data()
    platform = data.get("platform")
    login = data.get("login")

    # Save password to state
    await state.update_data(password=password)

    # Show confirmation with account details
    platform_name = get_text(language, "platform_tapaz" if platform == Platform.TAPAZ else "platform_lalafo")
    confirm_text = get_text(language, "confirm_account") + "\n\n"
    confirm_text += f"{get_text(language, 'select_platform')[:-1]}: {platform_name}\n"
    confirm_text += f"{get_text(language, 'enter_login')[:-1]}: {login}\n"
    confirm_text += f"{get_text(language, 'enter_password')[:-1]}: {'*' * len(password)}\n"

    await message.answer(
        confirm_text,
        reply_markup=get_account_confirm_keyboard(language),
    )

    # Set state to confirming
    await state.set_state(AccountStates.confirming)


@router.callback_query(F.data.startswith("acc_confirm:"), StateFilter(AccountStates.confirming))
async def handle_account_confirmation(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle account confirmation.

    - Save account using AccountService
    - Show success/error message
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
        await callback.message.edit_text(get_text(language, "account_cancelled"))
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
    login = data.get("login")
    password = data.get("password")

    if not all([platform, login, password]):
        await callback.answer("Missing account data", show_alert=True)
        await state.clear()
        return

    # Save account using AccountService
    account_service = AccountService(session)
    try:
        await account_service.upsert_account(
            user_id=user.id,
            platform=platform,
            login=login,
            secret=password,  # Password is stored as secret
        )

        # Show success message
        success_text = get_text(language, "account_added")
        await callback.message.edit_text(success_text)
        await callback.message.answer(
            get_text(language, "accounts_menu"),
            reply_markup=get_accounts_menu_keyboard(language),
        )

        await callback.answer()
    except Exception as e:
        # Handle errors gracefully
        error_text = get_text(language, "invalid_credentials")
        await callback.message.edit_text(f"{error_text}\n{str(e)}")
        await callback.message.answer(
            get_text(language, "accounts_menu"),
            reply_markup=get_accounts_menu_keyboard(language),
        )
        await callback.answer()
    finally:
        await state.clear()


@router.callback_query(F.data == "acc_back")
async def handle_back_callback(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle back callback.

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

