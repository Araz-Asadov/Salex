# salex/bot/keyboards/product_keyboards.py
"""
Product management keyboards.
"""

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

from salex.bot.locales import get_text


def get_condition_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get condition selection keyboard (New/Used).

    :param language: Language code.
    :return: InlineKeyboardMarkup with condition options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text(language, "condition_new"),
                    callback_data="product_condition:new",
                ),
                InlineKeyboardButton(
                    text=get_text(language, "condition_used"),
                    callback_data="product_condition:used",
                ),
            ],
        ]
    )
    return keyboard


def get_ai_description_choice_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get AI description choice keyboard (Yes/No).

    :param language: Language code.
    :return: InlineKeyboardMarkup with Yes/No options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text(language, "ai_description_yes"),
                    callback_data="product_ai_desc:yes",
                ),
                InlineKeyboardButton(
                    text=get_text(language, "ai_description_no"),
                    callback_data="product_ai_desc:no",
                ),
            ],
        ]
    )
    return keyboard


def get_ai_description_apply_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get AI description apply keyboard (Use/Continue).

    :param language: Language code.
    :return: InlineKeyboardMarkup with Use/Continue options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text(language, "ai_description_use"),
                    callback_data="product_ai_desc_apply:use",
                ),
                InlineKeyboardButton(
                    text=get_text(language, "ai_description_continue"),
                    callback_data="product_ai_desc_apply:continue",
                ),
            ],
        ]
    )
    return keyboard


def get_ai_price_choice_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get AI price choice keyboard (Yes/No).

    :param language: Language code.
    :return: InlineKeyboardMarkup with Yes/No options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text(language, "ai_price_yes"),
                    callback_data="product_ai_price:yes",
                ),
                InlineKeyboardButton(
                    text=get_text(language, "ai_price_no"),
                    callback_data="product_ai_price:no",
                ),
            ],
        ]
    )
    return keyboard


def get_ai_price_apply_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get AI price apply keyboard (Use/Continue).

    :param language: Language code.
    :return: InlineKeyboardMarkup with Use/Continue options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text(language, "ai_price_use"),
                    callback_data="product_ai_price_apply:use",
                ),
                InlineKeyboardButton(
                    text=get_text(language, "ai_price_continue"),
                    callback_data="product_ai_price_apply:continue",
                ),
            ],
        ]
    )
    return keyboard


def get_category_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get category selection keyboard.

    :param language: Language code.
    :return: InlineKeyboardMarkup with category options.
    """
    # Common categories - can be expanded
    categories = [
        ("Electronics", "Electronics", "Электроника"),
        ("Clothing", "Clothing", "Одежда"),
        ("Furniture", "Furniture", "Мебель"),
        ("Vehicles", "Vehicles", "Транспорт"),
        ("Real Estate", "Real Estate", "Недвижимость"),
        ("Other", "Other", "Другое"),
    ]
    
    category_map = {
        "az": ["Elektronika", "Geyim", "Mebel", "Nəqliyyat", "Daşınmaz əmlak", "Digər"],
        "en": ["Electronics", "Clothing", "Furniture", "Vehicles", "Real Estate", "Other"],
        "ru": ["Электроника", "Одежда", "Мебель", "Транспорт", "Недвижимость", "Другое"],
    }
    
    buttons = []
    category_names = category_map.get(language, category_map["en"])
    
    for i, cat_name in enumerate(category_names):
        buttons.append([
            InlineKeyboardButton(
                text=cat_name,
                callback_data=f"product_category:{cat_name.lower().replace(' ', '_')}",
            )
        ])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    return keyboard


def get_images_complete_keyboard(language: str = "en") -> ReplyKeyboardMarkup:
    """
    Get images complete keyboard.

    :param language: Language code.
    :return: ReplyKeyboardMarkup with "Images complete" button.
    """
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=get_text(language, "images_complete")),
            ],
        ],
        resize_keyboard=True,
    )
    return keyboard


def get_confirm_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get product confirmation keyboard.

    :param language: Language code.
    :return: InlineKeyboardMarkup with Confirm/Cancel options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🟩 " + get_text(language, "confirm"),
                    callback_data="product_confirm:yes",
                ),
                InlineKeyboardButton(
                    text="🟥 " + get_text(language, "cancel"),
                    callback_data="product_confirm:no",
                ),
            ],
        ]
    )
    return keyboard


def get_telegram_share_keyboard(language: str = "en") -> InlineKeyboardMarkup:
    """
    Get Telegram share choice keyboard (Yes/No).

    :param language: Language code.
    :return: InlineKeyboardMarkup with Yes/No options.
    """
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text(language, "telegram_share_yes"),
                    callback_data="product_share:yes",
                ),
                InlineKeyboardButton(
                    text=get_text(language, "telegram_share_no"),
                    callback_data="product_share:no",
                ),
            ],
        ]
    )
    return keyboard


def get_final_keyboard(language: str = "en") -> ReplyKeyboardMarkup:
    """
    Get final keyboard after product publish (Add another / Main menu).

    :param language: Language code.
    :return: ReplyKeyboardMarkup with final options.
    """
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=get_text(language, "add_another_product")),
            ],
            [
                KeyboardButton(text=get_text(language, "back_to_menu")),
            ],
        ],
        resize_keyboard=True,
    )
    return keyboard

