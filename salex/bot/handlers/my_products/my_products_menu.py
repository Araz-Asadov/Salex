# salex/bot/handlers/my_products/my_products_menu.py
"""
My Products menu handler.
"""

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_empty_products_keyboard
from salex.bot.locales import get_text, LANG_EN, SUPPORTED_LANGUAGES
from salex.bot.states.my_products import MyProductsStates
from salex.core.config import settings
from salex.integrations.api.lalafo_client import LalafoApiClient
from salex.integrations.api.tapaz_client import TapAzApiClient
from salex.integrations.selenium.browser_manager import BrowserManager
from salex.integrations.selenium.lalafo_selenium_client import LalafoSeleniumClient
from salex.integrations.selenium.tapaz_selenium_client import TapAzSeleniumClient
from salex.services.limit_service import LimitService
from salex.services.package_service import PackageService
from salex.services.product_service import ProductService
from salex.services.user_service import UserService

router = Router(name="my_products_menu")


def get_all_my_products_button_texts() -> list[str]:
    """
    Get all possible my products button texts in all languages.

    :return: List of all possible button texts.
    """
    texts = []
    for lang in SUPPORTED_LANGUAGES:
        texts.append(get_text(lang, "my_products"))
    return texts


async def get_service_instances(session: AsyncSession) -> ProductService:
    """
    Create and return ProductService instance.

    :param session: Database session.
    :return: ProductService instance.
    """
    package_service = PackageService(session)
    limit_service = LimitService(session, package_service)
    
    # Create API clients (these might be None if not configured)
    tapaz_api = None
    lalafo_api = None
    if settings.TAPAZ_API_BASE_URL:
        try:
            tapaz_api = TapAzApiClient(base_url=settings.TAPAZ_API_BASE_URL)
        except Exception:
            pass
    if settings.LALAFO_API_BASE_URL:
        try:
            lalafo_api = LalafoApiClient(base_url=settings.LALAFO_API_BASE_URL)
        except Exception:
            pass
    
    # Create Selenium clients (if available)
    tapaz_selenium = None
    lalafo_selenium = None
    try:
        if BrowserManager and TapAzSeleniumClient and LalafoSeleniumClient and settings.CHROME_DRIVER_PATH:
            browser_manager = BrowserManager(driver_path=settings.CHROME_DRIVER_PATH)
            tapaz_selenium = TapAzSeleniumClient(browser_manager)
            lalafo_selenium = LalafoSeleniumClient(browser_manager)
    except Exception:
        pass
    
    product_service = ProductService(
        session=session,
        limit_service=limit_service,
        tapaz_api_client=tapaz_api,
        lalafo_api_client=lalafo_api,
        tapaz_selenium_client=tapaz_selenium,
        lalafo_selenium_client=lalafo_selenium,
    )
    
    return product_service


@router.message(F.text.in_(get_all_my_products_button_texts()))
async def handle_my_products_button(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle My Products button click from main menu.

    - Fetch user products
    - Show list or empty message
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

    # Get ProductService
    product_service = await get_service_instances(session)

    # Get user products
    try:
        products = await product_service.get_user_products(user.id)

        if not products:
            # No products
            await message.answer(
                get_text(language, "my_products_empty"),
                reply_markup=get_empty_products_keyboard(language),
            )
        else:
            # Save products to state for list view
            await state.update_data(products=products, current_page=0)
            await state.set_state(MyProductsStates.viewing_list)
            
            # Show products list
            from salex.bot.handlers.my_products.view_products_list import show_products_list
            await show_products_list(message, session, state, products, 0, language)
    except Exception as e:
        await message.answer(f"Error loading products: {str(e)}")

