# salex_backend/services/limit_service.py
"""
LimitService: enforces daily publish limits based on packages and daily_usage.
"""

from __future__ import annotations

from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from .exceptions import LimitExceededError
from .package_service import PackageService


class LimitService:
    """
    Service for checking and registering daily publish limits.

    Behaviour (per README):

        - Basic package:
            - daily_limit = 2.
            - User can publish at most 2 times per calendar day.
        - Premium package:
            - daily_limit = None (unlimited).

        check_can_publish(user_id):
            - Reads active package via PackageService.
            - If daily_limit is None -> return immediately.
            - Otherwise:
                - Look up DailyUsage for (user_id, today).
                - If published_count >= daily_limit -> raise LimitExceededError.

        register_publish(user_id):
            - After successful publish:
                - Increment DailyUsage.published_count for today,
                  or create a new row with published_count = 1.
    """

    def __init__(self, session: AsyncSession, package_service: PackageService):
        self._session = session
        self._package_service = package_service

    async def check_can_publish(self, user_id: int) -> None:
        """
        Ensure the user is allowed to publish today.

        TODO:
            - Get active package via PackageService.
            - If package has daily_limit is None -> return.
            - Otherwise read/create DailyUsage row and compare counts.
            - Raise LimitExceededError if limit exceeded.
        """
        # TODO: implement limit check
        return None

    async def register_publish(self, user_id: int, usage_date: date | None = None) -> None:
        """
        Register a successful publish in DailyUsage.

        :param usage_date: Optional explicit date; if None, use today's date.

        TODO:
            - Find or create DailyUsage row for (user_id, usage_date).
            - Increment published_count.
        """
        # TODO: implement usage increment
        return None