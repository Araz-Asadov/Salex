# salex_backend/services/account_service.py
"""
AccountService: manages Tap.az / Lalafo accounts per user.
"""

from collections.abc import Sequence
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from salex.models import Account


class AccountService:
    """Service for marketplace accounts."""

    def __init__(self, session: AsyncSession):
        """
        Initialize AccountService.

        :param session: Async SQLAlchemy session.
        """
        self._session = session

    async def get_user_account(self, user_id: int, platform: str) -> Optional[Account]:
        """
        Return user's account for a given platform, if any.

        TODO:
            - Query accounts table by user_id and platform.
        """
        # TODO: implement query
        return None

    async def list_user_accounts(self, user_id: int) -> Sequence[Account]:
        """
        List all marketplace accounts for the given user.

        TODO:
            - Query accounts table by user_id.
        """
        # TODO: implement query
        return []

    async def upsert_account(
        self,
        user_id: int,
        platform: str,
        login: str,
        secret: str,
    ) -> Account:
        """
        Create or update a user's account for a given platform.

        - secret should be stored encrypted (password_encrypted).
        - If account exists, update login/secret/meta.
        - If not, create a new record.

        TODO:
            - Encrypt secret.
            - Upsert logic.
        """
        # TODO: implement upsert
        raise NotImplementedError

    async def disable_account(self, user_id: int, platform: str) -> None:
        """
        Mark an account as disabled for a user/platform.

        TODO:
            - Fetch account.
            - Update status to 'disabled'.
        """
        # TODO: implement disable
        raise NotImplementedError