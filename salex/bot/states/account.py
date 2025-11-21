# salex/bot/states/account.py
"""
FSM states for account management.
"""

from aiogram.fsm.state import State, StatesGroup


class AccountStates(StatesGroup):
    """FSM states for adding/updating marketplace accounts."""

    # Platform selection
    selecting_platform = State()

    # Login input
    entering_login = State()

    # Password input
    entering_password = State()

    # Confirmation
    confirming = State()


class DeleteAccountStates(StatesGroup):
    """FSM states for deleting accounts."""

    # Platform selection for deletion
    selecting_platform = State()

    # Confirmation
    confirming = State()

