# salex_backend/services/package_service.py
"""
PackageService: manages packages and user_packages.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from .exceptions import PackageNotFoundError


class PackageService:
    """
    Service for reading and assigning subscription packages.

    Behaviour (per README):

        - get_active_package(user_id) returns current package info:
            {
              "code": "basic" | "premium",
              "daily_limit": 2 | None,
              "is_ai_enabled": bool,
              "is_telegram_share_enabled": bool,
              "expires_at": datetime | None,
            }

        - If user has no active user_package row:
            - Implementation may either:
              a) return a default BASIC package descriptor, or
              b) raise PackageNotFoundError and let caller handle Basic defaults.
    """

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_active_package(self, user_id: int) -> Optional[Dict[str, Any]]:
        """
        Get active package for the given user.

        TODO:
            - Join user_packages with packages.
            - Filter on is_active and (expires_at is null or >= now()).
            - Map DB row into the dict structure expected by services/bot.
            - Decide whether to return Basic fallback or None.
        """
        # TODO: implement DB lookup
        return None

    async def assign_package(
        self,
        user_id: int,
        package_code: str,
        expires_at: Optional[datetime] = None,
    ) -> None:
        """
        Assign a package to a user (e.g. Basic/Premium).

        TODO:
            - Find Package by code.
            - Deactivate existing active user_packages if needed.
            - Create new UserPackage with started_at and optional expires_at.
        """
        # TODO: implement assignment
        raise NotImplementedError