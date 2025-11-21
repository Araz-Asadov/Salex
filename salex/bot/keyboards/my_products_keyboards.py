# salex/bot/keyboards/my_products_keyboards.py
"""
My Products keyboards.
"""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

from salex.bot.locales import get_text


def get_products_list_keyboard(products: list, language: str = "en", page: int = 0, per_page: int = 10) -> InlineKeyboardMarkup:
    """
    Get products list keyboard with pagination.

    :param products: List of product data dictionaries.
    :param language: Language code.
    :param page: Current page number (0-indexed).
    :param per_page: Items per page.
    :return: InlineKeyboardMarkup with product buttons.
    """
    buttons = []
    
    # Calculate pagination
    start_idx = page * per_page
    end_idx = start_idx + per_page
    page_products = products[start_idx:end_idx]
    
    # Add product buttons
    for product in page_products:
        product_id = product.get("product_id") or product.get("id")
        title = product.get("title", "N/A")
        # Truncate long titles
        display_title = title[:30] + "..." if len(title) > 30 else title
        buttons.append([
            InlineKeyboardButton(
                text=display_title,
                callback_data=f"product_view:{product_id}",
            )
        ])
    
    # Add pagination buttons if needed
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(
                text="◀ " + get_text(language, "btn_back"),
                callback_data=f"products_page:{page - 1}",
            )
        )
    if end_idx < len(products):
        nav_buttons.append(
            InlineKeyboardButton(
                text="▶ Next",
                callback_data=f"products_page:{page + 1}",
            )
        )
    
    if nav_buttons:
        buttons.append(nav_buttons)
    
    # Add back button
    buttons.append([
        InlineKeyboardButton(
            text=get_text(language, "btn_home"),
            callback_data="products_home",
        )
    ])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    return keyboard


def get_product_detail_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get product detail view keyboard.

    :param language: Language code.
    :return: InlineKeyboardMarkup with back/home buttons.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text(language, "btn_back"),
                    callback_data="product_back",
                ),
                InlineKeyboardButton(
                    text=get_text(language, "btn_home"),
                    callback_data="products_home",
                ),
            ],
        ]
    )
    return keyboard


def get_empty_products_keyboard(language: str = "en") -> ReplyKeyboardMarkup:
    """
    Get keyboard for empty products list.

    :param language: Language code.
    :return: ReplyKeyboardMarkup with home button.
    """
    from salex.bot.keyboards import get_main_menu_keyboard
    return get_main_menu_keyboard(language)

