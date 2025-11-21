# salex_backend/bot/middlewares/database.py
"""
Database session middleware for Aiogram handlers.
"""

from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from sqlalchemy.ext.asyncio import AsyncSession

from salex.core.db import AsyncSessionLocal


class DatabaseMiddleware(BaseMiddleware):
    """
    Middleware that provides a database session to handlers.

    Handlers can access the session via data['session'].
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        """
        Inject database session into handler data.

        :param handler: Handler function.
        :param event: Telegram event.
        :param data: Handler data dictionary.
        :return: Handler result.
        """
        async with AsyncSessionLocal() as session:
            data["session"] = session
            try:
                return await handler(event, data)
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()

