# salex/bot/handlers/products.py
"""
Product management handlers (add, list, edit products).
"""

from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, PhotoSize
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import (
    get_condition_keyboard,
    get_ai_description_choice_keyboard,
    get_ai_description_apply_keyboard,
    get_ai_price_choice_keyboard,
    get_ai_price_apply_keyboard,
    get_category_keyboard,
    get_images_complete_keyboard,
    get_confirm_keyboard,
    get_telegram_share_keyboard,
    get_final_keyboard,
    get_main_menu_keyboard,
)
from salex.bot.locales import get_text, LANG_EN, SUPPORTED_LANGUAGES
from salex.bot.states.product import AddProductState
from salex.core.config import settings
from salex.integrations.api.lalafo_client import LalafoApiClient
from salex.integrations.api.tapaz_client import TapAzApiClient
# Selenium clients - may not be available
try:
    from salex.integrations.selenium.browser_manager import BrowserManager
    from salex.integrations.selenium.lalafo_selenium_client import LalafoSeleniumClient
    from salex.integrations.selenium.tapaz_selenium_client import TapAzSeleniumClient
except ImportError:
    BrowserManager = None
    LalafoSeleniumClient = None
    TapAzSeleniumClient = None
from salex.services.ai_service import AiService
from salex.services.exceptions import LimitExceededError, PublishFailedError
from salex.services.limit_service import LimitService
from salex.services.package_service import PackageService
from salex.services.product_service import ProductService
from salex.services.telegram_share_service import TelegramShareService
from salex.services.user_service import UserService

router = Router(name="products")


def get_all_add_product_button_texts() -> list[str]:
    """
    Get all possible add product button texts in all languages.

    :return: List of all possible button texts.
    """
    texts = []
    for lang in SUPPORTED_LANGUAGES:
        texts.append(get_text(lang, "add_product"))
    return texts


async def get_user_language(session: AsyncSession, telegram_id: int) -> str:
    """
    Helper to get user language.

    :param session: Database session.
    :param telegram_id: Telegram user ID.
    :return: Language code.
    """
    user_service = UserService(session)
    language = await user_service.get_user_language(telegram_id)
    return language if language else LANG_EN


async def get_user_id(session: AsyncSession, telegram_id: int) -> int:
    """
    Helper to get user_id from telegram_id.

    :param session: Database session.
    :param telegram_id: Telegram user ID.
    :return: User ID.
    """
    user_service = UserService(session)
    user = await user_service.get_user_by_telegram_id(telegram_id)
    if user is None:
        raise ValueError(f"User with telegram_id {telegram_id} not found")
    return user.id


async def get_service_instances(session: AsyncSession) -> dict:
    """
    Create and return service instances.

    :param session: Database session.
    :return: Dictionary with service instances.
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
    if BrowserManager and TapAzSeleniumClient and LalafoSeleniumClient and settings.CHROME_DRIVER_PATH:
        try:
            browser_manager = BrowserManager(driver_path=settings.CHROME_DRIVER_PATH)
            tapaz_selenium = TapAzSeleniumClient(browser_manager)
            lalafo_selenium = LalafoSeleniumClient(browser_manager)
        except Exception:
            pass  # Selenium not available
    
    product_service = ProductService(
        session=session,
        limit_service=limit_service,
        tapaz_api_client=tapaz_api,
        lalafo_api_client=lalafo_api,
        tapaz_selenium_client=tapaz_selenium,
        lalafo_selenium_client=lalafo_selenium,
    )
    
    ai_service = AiService(session=session, api_key=settings.AI_API_KEY)
    telegram_share_service = TelegramShareService(session=session, package_service=package_service)
    
    return {
        "package_service": package_service,
        "limit_service": limit_service,
        "product_service": product_service,
        "ai_service": ai_service,
        "telegram_share_service": telegram_share_service,
    }


@router.message(F.text.in_(get_all_add_product_button_texts()))
async def handle_add_product(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle Add Product button click.

    - Start product flow
    - Create draft product
    - Ask for condition
    """
    telegram_id = message.from_user.id
    language = await get_user_language(session, telegram_id)
    user_id = await get_user_id(session, telegram_id)
    
    # Get service instances
    services = await get_service_instances(session)
    product_service = services["product_service"]
    
    # Start product flow
    try:
        product_id = await product_service.start_product_flow(user_id)
        
        # Save product_id to state
        await state.update_data(product_id=product_id)
        
        # Ask for condition
        condition_text = get_text(language, "select_condition")
        await message.answer(
            condition_text,
            reply_markup=get_condition_keyboard(language),
        )
        
        await state.set_state(AddProductState.select_condition)
    except Exception as e:
        await message.answer(f"Error starting product flow: {str(e)}")


@router.callback_query(F.data.startswith("product_condition:"), StateFilter(AddProductState.select_condition))
async def handle_condition_selection(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle condition selection (New/Used).

    - Save condition
    - Ask for title
    """
    condition = callback.data.split(":")[1]  # "new" or "used"
    
    language = await get_user_language(session, callback.from_user.id)
    data = await state.get_data()
    product_id = data.get("product_id")
    
    if not product_id:
        await callback.answer("Product not found", show_alert=True)
        return
    
    # Get service instances
    services = await get_service_instances(session)
    product_service = services["product_service"]
    
    # Save condition
    await product_service.update_product(product_id, condition=condition)
    await state.update_data(condition=condition)
    
    # Ask for title
    title_text = get_text(language, "enter_title")
    await callback.message.edit_text(title_text)
    await callback.message.answer(title_text)
    
    await state.set_state(AddProductState.enter_title)
    await callback.answer()


@router.message(StateFilter(AddProductState.enter_title))
async def handle_title_input(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle title input.

    - Save title
    - Ask for description
    """
    title = message.text.strip()
    
    if not title:
        await message.answer("Please enter a valid title.")
        return
    
    language = await get_user_language(session, message.from_user.id)
    data = await state.get_data()
    product_id = data.get("product_id")
    
    if not product_id:
        await message.answer("Product not found")
        return
    
    # Get service instances
    services = await get_service_instances(session)
    product_service = services["product_service"]
    
    # Save title
    await product_service.update_product(product_id, title=title)
    await state.update_data(title=title)
    
    # Ask for description
    desc_text = get_text(language, "enter_description")
    await message.answer(desc_text)
    
    await state.set_state(AddProductState.enter_description)


@router.message(StateFilter(AddProductState.enter_description))
async def handle_description_input(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle description input.

    - Check if Premium
    - If Premium: ask for AI suggestion
    - If Basic: save and continue to price
    """
    description = message.text.strip()
    
    if not description:
        await message.answer("Please enter a valid description.")
        return
    
    language = await get_user_language(session, message.from_user.id)
    telegram_id = message.from_user.id
    user_id = await get_user_id(session, telegram_id)
    data = await state.get_data()
    product_id = data.get("product_id")
    
    if not product_id:
        await message.answer("Product not found")
        return
    
    # Get service instances
    services = await get_service_instances(session)
    product_service = services["product_service"]
    package_service = services["package_service"]
    
    # Check if Premium (has AI enabled)
    package = await package_service.get_active_package(user_id)
    is_premium = package and package.get("is_ai_enabled", False) if package else False
    
    # Save description to state (will be saved later)
    await state.update_data(description=description)
    
    if is_premium:
        # Ask for AI description suggestion
        ai_question = get_text(language, "ai_description_question")
        await message.answer(
            ai_question,
            reply_markup=get_ai_description_choice_keyboard(language),
        )
        await state.set_state(AddProductState.ai_description_choice)
    else:
        # Basic: save and continue to price
        await product_service.update_product(product_id, description=description)
        price_text = get_text(language, "enter_price")
        await message.answer(price_text)
        await state.set_state(AddProductState.enter_price)


@router.callback_query(F.data.startswith("product_ai_desc:"), StateFilter(AddProductState.ai_description_choice))
async def handle_ai_description_choice(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle AI description choice (Yes/No).

    - If Yes: call AI service and show suggestion
    - If No: save description and continue to price
    """
    choice = callback.data.split(":")[1]  # "yes" or "no"
    
    language = await get_user_language(session, callback.from_user.id)
    telegram_id = callback.from_user.id
    user_id = await get_user_id(session, telegram_id)
    data = await state.get_data()
    product_id = data.get("product_id")
    description = data.get("description")
    
    if not product_id:
        await callback.answer("Product not found", show_alert=True)
        return
    
    # Get service instances
    services = await get_service_instances(session)
    product_service = services["product_service"]
    ai_service = services["ai_service"]
    
    if choice == "yes":
        # Call AI service
        try:
            ai_data = {"title": data.get("title"), "description": description}
            ai_description = await ai_service.generate_description(product_id, ai_data)
            
            # Show AI suggestion
            await callback.message.edit_text(f"AI suggestion:\n\n{ai_description}")
            await callback.message.answer(
                "Choose an option:",
                reply_markup=get_ai_description_apply_keyboard(language),
            )
            
            # Save AI description to state
            await state.update_data(ai_description=ai_description)
            await state.set_state(AddProductState.ai_description_apply)
        except Exception as e:
            # If AI fails, continue with user description
            await callback.message.edit_text(f"AI service error: {str(e)}\nUsing your description.")
            await product_service.update_product(product_id, description=description)
            price_text = get_text(language, "enter_price")
            await callback.message.answer(price_text)
            await state.set_state(AddProductState.enter_price)
    else:
        # No: save description and continue
        await product_service.update_product(product_id, description=description)
        price_text = get_text(language, "enter_price")
        await callback.message.edit_text(price_text)
        await callback.message.answer(price_text)
        await state.set_state(AddProductState.enter_price)
    
    await callback.answer()


@router.callback_query(F.data.startswith("product_ai_desc_apply:"), StateFilter(AddProductState.ai_description_apply))
async def handle_ai_description_apply(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle AI description apply (Use/Continue).

    - If Use: save AI description
    - If Continue: save user description
    - Continue to price
    """
    choice = callback.data.split(":")[1]  # "use" or "continue"
    
    language = await get_user_language(session, callback.from_user.id)
    data = await state.get_data()
    product_id = data.get("product_id")
    description = data.get("description")
    ai_description = data.get("ai_description")
    
    if not product_id:
        await callback.answer("Product not found", show_alert=True)
        return
    
    # Get service instances
    services = await get_service_instances(session)
    product_service = services["product_service"]
    
    if choice == "use" and ai_description:
        # Use AI description
        await product_service.update_product(product_id, description=ai_description)
    else:
        # Continue with user description
        await product_service.update_product(product_id, description=description)
    
    # Continue to price
    price_text = get_text(language, "enter_price")
    await callback.message.edit_text(price_text)
    await callback.message.answer(price_text)
    await state.set_state(AddProductState.enter_price)
    await callback.answer()


@router.message(StateFilter(AddProductState.enter_price))
async def handle_price_input(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle price input.

    - Check if Premium
    - If Premium: ask for AI price analysis
    - If Basic: save and continue to category
    """
    try:
        price = float(message.text.strip())
    except ValueError:
        await message.answer("Please enter a valid price (number).")
        return
    
    language = await get_user_language(session, message.from_user.id)
    telegram_id = message.from_user.id
    user_id = await get_user_id(session, telegram_id)
    data = await state.get_data()
    product_id = data.get("product_id")
    
    if not product_id:
        await message.answer("Product not found")
        return
    
    # Get service instances
    services = await get_service_instances(session)
    product_service = services["product_service"]
    package_service = services["package_service"]
    
    # Check if Premium
    package = await package_service.get_active_package(user_id)
    is_premium = package and package.get("is_ai_enabled", False) if package else False
    
    # Save price to state (will be saved later)
    await state.update_data(price=price)
    
    if is_premium:
        # Ask for AI price analysis
        ai_question = get_text(language, "ai_price_question")
        await message.answer(
            ai_question,
            reply_markup=get_ai_price_choice_keyboard(language),
        )
        await state.set_state(AddProductState.ai_price_choice)
    else:
        # Basic: save and continue to category
        await product_service.update_product(product_id, price=price, currency="AZN")
        category_text = get_text(language, "select_category")
        await message.answer(
            category_text,
            reply_markup=get_category_keyboard(language),
        )
        await state.set_state(AddProductState.select_category)


@router.callback_query(F.data.startswith("product_ai_price:"), StateFilter(AddProductState.ai_price_choice))
async def handle_ai_price_choice(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle AI price choice (Yes/No).

    - If Yes: call AI service and show suggestion
    - If No: save price and continue to category
    """
    choice = callback.data.split(":")[1]  # "yes" or "no"
    
    language = await get_user_language(session, callback.from_user.id)
    telegram_id = callback.from_user.id
    user_id = await get_user_id(session, telegram_id)
    data = await state.get_data()
    product_id = data.get("product_id")
    price = data.get("price")
    
    if not product_id:
        await callback.answer("Product not found", show_alert=True)
        return
    
    # Get service instances
    services = await get_service_instances(session)
    product_service = services["product_service"]
    ai_service = services["ai_service"]
    
    if choice == "yes":
        # Call AI service
        try:
            ai_data = {
                "title": data.get("title"),
                "description": data.get("description") or data.get("ai_description"),
                "price": price,
            }
            ai_result = await ai_service.analyze_price(product_id, ai_data)
            
            recommended_price = ai_result.get("recommended_price", price)
            reason = ai_result.get("reason", "")
            
            # Show AI suggestion
            suggestion_text = (
                f"AI Price Analysis:\n\n"
                f"Recommended price: {recommended_price} AZN\n"
                f"Reason: {reason}"
            )
            await callback.message.edit_text(suggestion_text)
            await callback.message.answer(
                "Choose an option:",
                reply_markup=get_ai_price_apply_keyboard(language),
            )
            
            # Save AI price to state
            await state.update_data(ai_price=recommended_price, ai_price_reason=reason)
            await state.set_state(AddProductState.ai_price_apply)
        except Exception as e:
            # If AI fails, continue with user price
            await callback.message.edit_text(f"AI service error: {str(e)}\nUsing your price.")
            await product_service.update_product(product_id, price=price, currency="AZN")
            category_text = get_text(language, "select_category")
            await callback.message.answer(
                category_text,
                reply_markup=get_category_keyboard(language),
            )
            await state.set_state(AddProductState.select_category)
    else:
        # No: save price and continue
        await product_service.update_product(product_id, price=price, currency="AZN")
        category_text = get_text(language, "select_category")
        await callback.message.edit_text(category_text)
        await callback.message.answer(
            category_text,
            reply_markup=get_category_keyboard(language),
        )
        await state.set_state(AddProductState.select_category)
    
    await callback.answer()


@router.callback_query(F.data.startswith("product_ai_price_apply:"), StateFilter(AddProductState.ai_price_apply))
async def handle_ai_price_apply(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle AI price apply (Use/Continue).

    - If Use: save AI price
    - If Continue: save user price
    - Continue to category
    """
    choice = callback.data.split(":")[1]  # "use" or "continue"
    
    language = await get_user_language(session, callback.from_user.id)
    data = await state.get_data()
    product_id = data.get("product_id")
    price = data.get("price")
    ai_price = data.get("ai_price")
    
    if not product_id:
        await callback.answer("Product not found", show_alert=True)
        return
    
    # Get service instances
    services = await get_service_instances(session)
    product_service = services["product_service"]
    
    if choice == "use" and ai_price:
        # Use AI price
        await product_service.update_product(product_id, price=ai_price, currency="AZN")
    else:
        # Continue with user price
        await product_service.update_product(product_id, price=price, currency="AZN")
    
    # Continue to category
    category_text = get_text(language, "select_category")
    await callback.message.edit_text(category_text)
    await callback.message.answer(
        category_text,
        reply_markup=get_category_keyboard(language),
    )
    await state.set_state(AddProductState.select_category)
    await callback.answer()


@router.callback_query(F.data.startswith("product_category:"), StateFilter(AddProductState.select_category))
async def handle_category_selection(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle category selection.

    - Save category
    - Ask for images
    """
    category = callback.data.split(":")[1]  # category name
    
    language = await get_user_language(session, callback.from_user.id)
    data = await state.get_data()
    product_id = data.get("product_id")
    
    if not product_id:
        await callback.answer("Product not found", show_alert=True)
        return
    
    # Get service instances
    services = await get_service_instances(session)
    product_service = services["product_service"]
    
    # Save category
    await product_service.update_product(product_id, category=category)
    await state.update_data(category=category)
    
    # Initialize images list in state
    await state.update_data(images=[])
    
    # Ask for images
    images_text = get_text(language, "upload_images")
    await callback.message.edit_text(images_text)
    await callback.message.answer(
        images_text,
        reply_markup=get_images_complete_keyboard(language),
    )
    
    await state.set_state(AddProductState.upload_images)
    await callback.answer()


@router.message(F.photo, StateFilter(AddProductState.upload_images))
async def handle_image_upload(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle image upload.

    - Save image URL to state
    - Add to product images via ProductService
    """
    if not message.photo:
        return
    
    # Get largest photo
    photo: PhotoSize = message.photo[-1]
    file_id = photo.file_id
    
    language = await get_user_language(session, message.from_user.id)
    data = await state.get_data()
    product_id = data.get("product_id")
    images = data.get("images", [])
    
    if not product_id:
        await message.answer("Product not found")
        return
    
    # Get service instances
    services = await get_service_instances(session)
    product_service = services["product_service"]
    
    # For now, we'll use file_id as URL (in production, download and store)
    # Save image via ProductService
    # Note: ProductService.update_product should handle images
    # For skeleton, we'll just store file_id in state
    images.append({"file_id": file_id, "position": len(images)})
    await state.update_data(images=images)
    
    # In real implementation, we'd call:
    # await product_service.update_product(product_id, images=[...])
    
    await message.answer(f"Image {len(images)} uploaded. Send more images or click 'Images complete'.")


@router.message(F.text, StateFilter(AddProductState.upload_images))
async def handle_images_complete(message: Message, session: AsyncSession, state: FSMContext) -> None:
    """
    Handle images complete button.

    - Show confirmation card
    """
    language = await get_user_language(session, message.from_user.id)
    images_complete_text = get_text(language, "images_complete")
    
    if message.text != images_complete_text:
        return
    
    data = await state.get_data()
    product_id = data.get("product_id")
    
    if not product_id:
        await message.answer("Product not found")
        return
    
    # Get service instances
    services = await get_service_instances(session)
    product_service = services["product_service"]
    
    # Get product data for confirmation
    product_data = await product_service.prepare_confirm_view(product_id)
    
    # Build confirmation message
    confirm_text = get_text(language, "product_confirm") + "\n\n"
    confirm_text += f"Title: {product_data.get('title', 'N/A')}\n"
    confirm_text += f"Description: {product_data.get('description', 'N/A')[:100]}...\n" if product_data.get('description') else "Description: N/A\n"
    confirm_text += f"Price: {product_data.get('price', 'N/A')} {product_data.get('currency', 'AZN')}\n"
    confirm_text += f"Condition: {data.get('condition', 'N/A')}\n"
    confirm_text += f"Category: {product_data.get('category', 'N/A')}\n"
    confirm_text += f"Images: {len(product_data.get('images', []))}\n"
    
    await message.answer(
        confirm_text,
        reply_markup=get_confirm_keyboard(language),
    )
    
    await state.set_state(AddProductState.confirm)


@router.callback_query(F.data.startswith("product_confirm:"), StateFilter(AddProductState.confirm))
async def handle_confirm(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle confirmation (Confirm/Cancel).

    - If Confirm: publish product
    - If Cancel: cancel flow
    """
    choice = callback.data.split(":")[1]  # "yes" or "no"
    
    language = await get_user_language(session, callback.from_user.id)
    telegram_id = callback.from_user.id
    user_id = await get_user_id(session, telegram_id)
    data = await state.get_data()
    product_id = data.get("product_id")
    
    if not product_id:
        await callback.answer("Product not found", show_alert=True)
        return
    
    if choice == "no":
        # Cancel
        await callback.message.edit_text(get_text(language, "cancel"))
        await callback.message.answer(
            get_text(language, "main_menu"),
            reply_markup=get_main_menu_keyboard(language),
        )
        await state.clear()
        await callback.answer()
        return
    
    # Get service instances
    services = await get_service_instances(session)
    product_service = services["product_service"]
    limit_service = services["limit_service"]
    package_service = services["package_service"]
    
    # Check limit
    try:
        await limit_service.check_can_publish(user_id)
    except LimitExceededError:
        await callback.message.edit_text("Daily limit exceeded. Please try again tomorrow.")
        await callback.message.answer(
            get_text(language, "main_menu"),
            reply_markup=get_main_menu_keyboard(language),
        )
        await state.clear()
        await callback.answer()
        return
    
    # Publish product
    try:
        await callback.message.edit_text("Publishing product...")
        publish_result = await product_service.publish_product(product_id)
        
        # Show publish result
        published_text = get_text(language, "product_published") + "\n\n"
        
        # Show platform links
        for result in publish_result.get("results", []):
            platform = result.get("platform", "")
            status = result.get("status", "")
            url = result.get("url")
            
            if status == "success" and url:
                platform_name = "Tap.az" if platform == "tapaz" else "Lalafo"
                published_text += f"{platform_name}: {url}\n"
        
        # Show daily limit for Basic
        package = await package_service.get_active_package(user_id)
        if package and package.get("daily_limit") is not None:
            # Basic package - show limit
            # Note: We'd need to get current usage count
            limit = package.get("daily_limit", 2)
            published_text += f"\n{get_text(language, 'daily_limit').format(current='?', limit=limit)}"
        
        await callback.message.edit_text(published_text)
        
        # Check if Premium and Telegram share enabled
        is_telegram_share_enabled = package and package.get("is_telegram_share_enabled", False) if package else False
        
        if is_telegram_share_enabled:
            # Ask for Telegram share
            share_question = get_text(language, "telegram_share_question")
            await callback.message.answer(
                share_question,
                reply_markup=get_telegram_share_keyboard(language),
            )
            await state.set_state(AddProductState.share_choice)
        else:
            # Show final keyboard
            await callback.message.answer(
                get_text(language, "main_menu"),
                reply_markup=get_final_keyboard(language),
            )
            await state.clear()
        
        await callback.answer()
    except PublishFailedError as e:
        await callback.message.edit_text(f"{get_text(language, 'product_publish_failed')}: {str(e)}")
        await callback.message.answer(
            get_text(language, "main_menu"),
            reply_markup=get_main_menu_keyboard(language),
        )
        await state.clear()
        await callback.answer()
    except Exception as e:
        await callback.message.edit_text(f"Error: {str(e)}")
        await callback.message.answer(
            get_text(language, "main_menu"),
            reply_markup=get_main_menu_keyboard(language),
        )
        await state.clear()
        await callback.answer()


@router.callback_query(F.data.startswith("product_share:"), StateFilter(AddProductState.share_choice))
async def handle_telegram_share(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle Telegram share choice (Yes/No).

    - If Yes: call TelegramShareService
    - Show final keyboard
    """
    choice = callback.data.split(":")[1]  # "yes" or "no"
    
    language = await get_user_language(session, callback.from_user.id)
    telegram_id = callback.from_user.id
    user_id = await get_user_id(session, telegram_id)
    data = await state.get_data()
    product_id = data.get("product_id")
    
    if choice == "yes" and product_id:
        # Get service instances
        services = await get_service_instances(session)
        telegram_share_service = services["telegram_share_service"]
        
        try:
            # Share to channels
            share_results = await telegram_share_service.share_product_to_channels(user_id, product_id)
            # Results are logged, we can show success message
            await callback.message.edit_text("Product shared to Telegram channels!")
        except Exception as e:
            await callback.message.edit_text(f"Error sharing: {str(e)}")
    
    # Show final keyboard
    await callback.message.answer(
        get_text(language, "main_menu"),
        reply_markup=get_final_keyboard(language),
    )
    await state.clear()
    await callback.answer()
