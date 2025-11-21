# salex/bot/states/my_products.py
"""
FSM states for my products module.
"""

from aiogram.fsm.state import State, StatesGroup


class MyProductsStates(StatesGroup):
    """FSM states for viewing products."""

    viewing_list = State()
    viewing_detail = State()

