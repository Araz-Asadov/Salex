# salex/bot/handlers/my_products/view_products_list.py
"""
View products list handler.
"""

from aiogram import Router, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from salex.bot.keyboards import get_products_list_keyboard, get_empty_products_keyboard, get_main_menu_keyboard
from salex.bot.locales import get_text, LANG_EN
from salex.bot.states.my_products import MyProductsStates
from salex.services.user_service import UserService

router = Router(name="view_products_list")


async def show_products_list(
    message: Message,
    session: AsyncSession,
    state: FSMContext,
    products: list,
    page: int,
    language: str,
) -> None:
    """
    Show products list.

    :param message: Message object.
    :param session: Database session.
    :param state: FSM context.
    :param products: List of products.
    :param page: Current page number.
    :param language: Language code.
    """
    # Format products list
    list_text = get_text(language, "my_products_list_header") + "\n\n"
    
    start_idx = page * 10
    end_idx = start_idx + 10
    page_products = products[start_idx:end_idx]
    
    for idx, product in enumerate(page_products, start=start_idx + 1):
        title = product.get("title", "N/A")
        status = product.get("status", "draft")
        category = product.get("category", "N/A")
        price = product.get("price")
        currency = product.get("currency", "AZN")
        created_at = product.get("created_at")
        
        # Format status
        status_map = {
            "draft": get_text(language, "product_status_draft"),
            "published": get_text(language, "product_status_published"),
            "failed": get_text(language, "product_status_failed"),
            "ready": get_text(language, "product_status_ready"),
            "archived": get_text(language, "product_status_archived"),
        }
        status_text = status_map.get(status, status)
        
        # Format date
        date_text = ""
        if created_at:
            if hasattr(created_at, "strftime"):
                date_text = created_at.strftime("%Y-%m-%d")
            else:
                date_text = str(created_at)[:10]
        
        list_text += f"{idx}. {title}\n"
        list_text += f"   {get_text(language, 'product_detail_status')}: {status_text}\n"
        if category != "N/A":
            list_text += f"   {get_text(language, 'product_detail_category')}: {category}\n"
        if price:
            list_text += f"   {get_text(language, 'product_detail_price')}: {price} {currency}\n"
        if date_text:
            list_text += f"   Tarix: {date_text}\n"
        list_text += "\n"
    
    list_text += get_text(language, "my_products_select_prompt")
    
    await message.answer(
        list_text,
        reply_markup=get_products_list_keyboard(products, language, page),
    )


@router.callback_query(F.data.startswith("products_page:"), StateFilter(MyProductsStates.viewing_list))
async def handle_pagination(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle pagination in products list.

    - Show next/previous page
    """
    page = int(callback.data.split(":")[1])
    
    user_service = UserService(session)
    telegram_id = callback.from_user.id
    language = await user_service.get_user_language(telegram_id)
    if language is None:
        language = LANG_EN
    
    # Get products from state
    data = await state.get_data()
    products = data.get("products", [])
    
    if not products:
        await callback.answer("No products found", show_alert=True)
        return
    
    # Update page in state
    await state.update_data(current_page=page)
    
    # Show products list
    await show_products_list(callback.message, session, state, products, page, language)
    await callback.answer()


@router.callback_query(F.data == "products_home")
async def handle_products_home(
    callback: CallbackQuery, session: AsyncSession, state: FSMContext
) -> None:
    """
    Handle home button from products list.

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

