# salex/bot/states/settings.py
"""
FSM states for settings module.
"""

from aiogram.fsm.state import State, StatesGroup


class SettingsStates(StatesGroup):
    """FSM states for settings management."""

    menu = State()
    selecting_language = State()
    notifications = State()
    about = State()
