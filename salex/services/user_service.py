# salex_backend/services/user_service.py
"""
UserService: manages Telegram users and their settings.
"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from salex.models import User, UserSettings


class UserService:
    """Service for Telegram user management."""

    def __init__(self, session: AsyncSession):
        """
        Initialize UserService.

        :param session: Async SQLAlchemy session.
        """
        self._session = session

    async def get_or_create_user(
        self,
        telegram_id: int,
        username: Optional[str] = None,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        language_code: Optional[str] = None,
    ) -> User:
        """
        Get existing user or create a new one.

        :param telegram_id: Telegram user ID.
        :param username: Telegram username.
        :param first_name: Telegram first name.
        :param last_name: Telegram last name.
        :param language_code: Telegram language code.
        :return: User instance.
        """
        result = await self._session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        user = result.scalar_one_or_none()

        if user is None:
            user = User(
                telegram_id=telegram_id,
                username=username,
                first_name=first_name,
                last_name=last_name,
                language_code=language_code,
            )
            self._session.add(user)
            await self._session.flush()

            # Create default UserSettings
            settings = UserSettings(user_id=user.id)
            self._session.add(settings)
            await self._session.flush()

        else:
            # Update user info if provided
            if username is not None:
                user.username = username
            if first_name is not None:
                user.first_name = first_name
            if last_name is not None:
                user.last_name = last_name
            if language_code is not None:
                user.language_code = language_code

        await self._session.commit()
        return user

    async def get_user_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        """
        Get user by Telegram ID.

        :param telegram_id: Telegram user ID.
        :return: User instance or None.
        """
        result = await self._session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        return result.scalar_one_or_none()

    async def update_user_language(self, telegram_id: int, language: str) -> None:
        """
        Update user's notification language in UserSettings.

        :param telegram_id: Telegram user ID.
        :param language: Language code (az, en, ru).
        """
        user = await self.get_user_by_telegram_id(telegram_id)
        if user is None:
            raise ValueError(f"User with telegram_id {telegram_id} not found")

        result = await self._session.execute(
            select(UserSettings).where(UserSettings.user_id == user.id)
        )
        settings = result.scalar_one_or_none()

        if settings is None:
            settings = UserSettings(user_id=user.id, notification_language=language)
            self._session.add(settings)
        else:
            settings.notification_language = language

        await self._session.commit()

    async def get_user_language(self, telegram_id: int) -> Optional[str]:
        """
        Get user's notification language.

        :param telegram_id: Telegram user ID.
        :return: Language code (az, en, ru) or None.
        """
        user = await self.get_user_by_telegram_id(telegram_id)
        if user is None:
            return None

        result = await self._session.execute(
            select(UserSettings).where(UserSettings.user_id == user.id)
        )
        settings = result.scalar_one_or_none()

        if settings is None:
            return None

        return settings.notification_language

    async def update_notifications(self, telegram_id: int, enabled: bool) -> None:
        """
        Update user's notification settings (auto_share_to_channels).

        :param telegram_id: Telegram user ID.
        :param enabled: Whether notifications are enabled.
        """
        user = await self.get_user_by_telegram_id(telegram_id)
        if user is None:
            raise ValueError(f"User with telegram_id {telegram_id} not found")

        result = await self._session.execute(
            select(UserSettings).where(UserSettings.user_id == user.id)
        )
        settings = result.scalar_one_or_none()

        if settings is None:
            settings = UserSettings(user_id=user.id, auto_share_to_channels=enabled)
            self._session.add(settings)
        else:
            settings.auto_share_to_channels = enabled

        await self._session.commit()

    async def get_notifications(self, telegram_id: int) -> bool:
        """
        Get user's notification settings.

        :param telegram_id: Telegram user ID.
        :return: Whether notifications are enabled.
        """
        user = await self.get_user_by_telegram_id(telegram_id)
        if user is None:
            return False

        result = await self._session.execute(
            select(UserSettings).where(UserSettings.user_id == user.id)
        )
        settings = result.scalar_one_or_none()

        if settings is None:
            return False

        return settings.auto_share_to_channels or False

    async def update_default_platforms(self, telegram_id: int, platforms: list[str]) -> None:
        """
        Update user's default platforms.

        :param telegram_id: Telegram user ID.
        :param platforms: List of platform codes (e.g., ["tapaz", "lalafo"]).
        """
        user = await self.get_user_by_telegram_id(telegram_id)
        if user is None:
            raise ValueError(f"User with telegram_id {telegram_id} not found")

        result = await self._session.execute(
            select(UserSettings).where(UserSettings.user_id == user.id)
        )
        settings = result.scalar_one_or_none()

        if settings is None:
            settings = UserSettings(user_id=user.id, default_platforms=platforms)
            self._session.add(settings)
        else:
            settings.default_platforms = platforms

        await self._session.commit()

    async def get_default_platforms(self, telegram_id: int) -> list[str]:
        """
        Get user's default platforms.

        :param telegram_id: Telegram user ID.
        :return: List of platform codes.
        """
        user = await self.get_user_by_telegram_id(telegram_id)
        if user is None:
            return []

        result = await self._session.execute(
            select(UserSettings).where(UserSettings.user_id == user.id)
        )
        settings = result.scalar_one_or_none()

        if settings is None:
            return []

        return settings.default_platforms or []

