# salex/bot/states/packages.py
"""
FSM states for packages module.
"""

from aiogram.fsm.state import State, StatesGroup


class PackageStates(StatesGroup):
    """FSM states for package management."""

    viewing_packages = State()
    viewing_premium = State()
    upgrading_premium = State()

