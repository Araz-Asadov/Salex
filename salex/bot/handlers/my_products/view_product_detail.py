# salex/bot/handlers/my_products/view_product_detail.py
"""
View product detail handler.
"""

from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_product_detail_keyboard, get_products_list_keyboard, get_main_menu_keyboard
from salex.bot.locales import get_text, LANG_EN
from salex.bot.states.my_products import MyProductsStates
from salex.core.config import settings
from salex.integrations.api.lalafo_client import LalafoApiClient
from salex.integrations.api.tapaz_client import TapAzApiClient
from salex.integrations.selenium.browser_manager import BrowserManager
from salex.integrations.selenium.lalafo_selenium_client import LalafoSeleniumClient
from salex.integrations.selenium.tapaz_selenium_client import TapAzSeleniumClient
from salex.models.enums import Platform, ListingStatus
from salex.services.limit_service import LimitService
from salex.services.package_service import PackageService
from salex.services.product_service import ProductService
from salex.services.user_service import UserService

router = Router(name="view_product_detail")


async def get_service_instances(session: AsyncSession) -> ProductService:
    """
    Create and return ProductService instance.

    :param session: Database session.
    :return: ProductService instance.
    """
    package_service = PackageService(session)
    limit_service = LimitService(session, package_service)
    
    # Create API clients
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
    
    # Create Selenium clients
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


@router.callback_query(F.data.startswith("product_view:"), StateFilter(MyProductsStates.viewing_list))
async def handle_product_view(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle product view callback.

    - Show product detail
    """
    product_id = int(callback.data.split(":")[1])
    
    user_service = UserService(session)
    telegram_id = callback.from_user.id
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN
    
    # Get ProductService
    product_service = await get_service_instances(session)
    
    # Get product detail
    try:
        product_detail = await product_service.get_product_detail(product_id)
        
        if not product_detail or not product_detail.get("title"):
            await callback.answer("Product not found", show_alert=True)
            return
        
        # Format product detail
        detail_text = f"📦 {get_text(language, 'product_detail_title')}\n\n"
        detail_text += f"{get_text(language, 'product_detail_title')}: {product_detail.get('title', 'N/A')}\n"
        
        description = product_detail.get("description")
        if description:
            # Truncate long descriptions
            desc_display = description[:200] + "..." if len(description) > 200 else description
            detail_text += f"{get_text(language, 'product_detail_description')}: {desc_display}\n"
        
        category = product_detail.get("category")
        if category:
            detail_text += f"{get_text(language, 'product_detail_category')}: {category}\n"
        
        price = product_detail.get("price")
        currency = product_detail.get("currency", "AZN")
        if price:
            detail_text += f"{get_text(language, 'product_detail_price')}: {price} {currency}\n"
        
        condition = product_detail.get("condition")
        if condition:
            condition_text = get_text(language, "condition_new" if condition == "new" else "condition_used")
            detail_text += f"{get_text(language, 'product_detail_condition')}: {condition_text}\n"
        
        images_count = product_detail.get("images_count", 0)
        detail_text += f"{get_text(language, 'product_detail_images')}: {images_count}\n"
        
        # Status
        status = product_detail.get("status", "draft")
        status_map = {
            "draft": get_text(language, "product_status_draft"),
            "published": get_text(language, "product_status_published"),
            "failed": get_text(language, "product_status_failed"),
            "ready": get_text(language, "product_status_ready"),
            "archived": get_text(language, "product_status_archived"),
        }
        status_text = status_map.get(status, status)
        detail_text += f"{get_text(language, 'product_detail_status')}: {status_text}\n\n"
        
        # Platform listings
        platform_listings = product_detail.get("platform_listings", [])
        if platform_listings:
            detail_text += f"{get_text(language, 'product_detail_platforms')}:\n"
            for listing in platform_listings:
                platform = listing.get("platform", "")
                url = listing.get("url")
                listing_status = listing.get("status", "")
                
                platform_name = get_text(language, "product_detail_tapaz" if platform == Platform.TAPAZ else "product_detail_lalafo")
                
                status_map_listing = {
                    "published": get_text(language, "listing_status_published"),
                    "deleted": get_text(language, "listing_status_deleted"),
                    "hidden": get_text(language, "listing_status_hidden"),
                    "error": get_text(language, "listing_status_error"),
                }
                listing_status_text = status_map_listing.get(listing_status, listing_status)
                
                detail_text += f"  • {platform_name}: "
                if url:
                    detail_text += f"{url}\n"
                else:
                    detail_text += f"{listing_status_text}\n"
        
        # Update state
        await state.update_data(current_product_id=product_id)
        await state.set_state(MyProductsStates.viewing_detail)
        
        await callback.message.edit_text(detail_text)
        await callback.message.answer(
            detail_text,
            reply_markup=get_product_detail_keyboard(language),
        )
        
        await callback.answer()
    except Exception as e:
        await callback.answer(f"Error loading product: {str(e)}", show_alert=True)


@router.callback_query(F.data == "product_back", StateFilter(MyProductsStates.viewing_detail))
async def handle_product_back(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle back button from product detail.

    - Return to products list
    """
    user_service = UserService(session)
    telegram_id = callback.from_user.id
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN
    
    # Get products from state
    data = await state.get_data()
    products = data.get("products", [])
    current_page = data.get("current_page", 0)
    
    if not products:
        await callback.answer("No products found", show_alert=True)
        return
    
    # Return to list view
    await state.set_state(MyProductsStates.viewing_list)
    
    from salex.bot.handlers.my_products.view_products_list import show_products_list
    await show_products_list(callback.message, session, state, products, current_page, language)
    
    await callback.answer()


@router.callback_query(F.data == "products_home", StateFilter(MyProductsStates.viewing_detail))
async def handle_product_detail_home(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle home button from product detail.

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

