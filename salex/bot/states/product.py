# salex/bot/states/product.py
"""
FSM states for product management.
"""

from aiogram.fsm.state import State, StatesGroup


class AddProductState(StatesGroup):
    """FSM states for adding a new product."""

    select_condition = State()
    enter_title = State()
    enter_description = State()
    ai_description_choice = State()
    ai_description_apply = State()
    enter_price = State()
    ai_price_choice = State()
    ai_price_apply = State()
    select_category = State()
    upload_images = State()
    confirm = State()
    publish = State()
    share_choice = State()

