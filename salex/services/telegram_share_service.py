# salex_backend/services/telegram_share_service.py
"""
TelegramShareService: handles sharing products to Telegram sales channels.
"""

from __future__ import annotations

from typing import Any, Dict, List

from sqlalchemy.ext.asyncio import AsyncSession

from .package_service import PackageService
from .exceptions import DomainError


class TelegramShareService:
    """
    Service for sharing product to Telegram channels (Premium feature).

    Responsibilities (per README):

        - Check user's active package: is_telegram_share_enabled must be True.
        - Determine which channels to share to (from user_settings or another config).
        - Use bot-level capabilities (not implemented here) to send messages.
        - Persist TelegramShareLog entries with status per channel.
        - Return a list of results for each attempted share.
    """

    def __init__(self, session: AsyncSession, package_service: PackageService):
        self._session = session
        self._package_service = package_service

    async def share_product_to_channels(self, user_id: int, product_id: int) -> List[Dict[str, Any]]:
        """
        Share a product to configured Telegram channels for the user.

        Return example:
            [
              {
                "channel_id": int,
                "message_id": int | None,
                "status": "success" | "error",
                "error": str | None,
              },
              ...
            ]

        TODO:
            - Check active package (must have is_telegram_share_enabled=True).
            - Load user settings / channel configs.
            - For each channel:
                - Call out to bot layer (e.g. via callback) to send message.
                - Persist TelegramShareLog.
            - Return structured result list.
        """
        # TODO: implement Telegram share orchestration
        return []