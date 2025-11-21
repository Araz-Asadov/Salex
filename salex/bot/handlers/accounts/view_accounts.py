# salex/bot/handlers/accounts/view_accounts.py
"""
View accounts handler.
"""

from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_accounts_menu_keyboard
from salex.bot.locales import get_text, LANG_EN, SUPPORTED_LANGUAGES
from salex.models.enums import Platform, AccountStatus
from salex.services.account_service import AccountService
from salex.services.user_service import UserService

router = Router(name="view_accounts")


def get_all_view_accounts_button_texts() -> list[str]:
    """
    Get all possible view accounts button texts in all languages.

    :return: List of all possible button texts.
    """
    texts = []
    for lang in SUPPORTED_LANGUAGES:
        texts.append(get_text(lang, "view_accounts"))
    return texts


@router.message(F.text.in_(get_all_view_accounts_button_texts()))
async def handle_view_accounts(message: Message, session: AsyncSession) -> None:
    """
    Handle View Accounts button click.

    - List all user accounts
    - Show formatted list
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

    # Get accounts using AccountService
    account_service = AccountService(session)
    accounts = await account_service.list_user_accounts(user.id)

    if not accounts:
        # No accounts found
        await message.answer(
            get_text(language, "account_not_found"),
            reply_markup=get_accounts_menu_keyboard(language),
        )
        return

    # Format accounts list
    accounts_text = "📄 " + get_text(language, "view_accounts") + ":\n\n"

    for account in accounts:
        platform = account.platform
        platform_name = get_text(language, "platform_tapaz" if platform == Platform.TAPAZ else "platform_lalafo")
        login = account.login
        status = account.status

        # Get status text
        if status == AccountStatus.ACTIVE:
            status_text = get_text(language, "account_status_active")
        elif status == AccountStatus.ERROR:
            status_text = get_text(language, "account_status_error")
        elif status == AccountStatus.DISABLED:
            status_text = get_text(language, "account_status_disabled")
        else:
            status_text = status

        accounts_text += f"🔹 {platform_name}\n"
        accounts_text += f"   Login: {login}\n"
        accounts_text += f"   Status: {status_text}\n\n"

    await message.answer(
        accounts_text,
        reply_markup=get_accounts_menu_keyboard(language),
    )

