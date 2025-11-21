# salex_backend/core/db.py
"""
Async SQLAlchemy engine and session factory.
"""

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from .config import settings
from salex.models.base import Base


engine = create_async_engine(
    str(settings.DATABASE_URL),
    echo=False,
    future=True,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    expire_on_commit=False,
    class_=AsyncSession,
)


async def get_session() -> AsyncIterator[AsyncSession]:
    """
    Dependency-style async session generator (for FastAPI or manual usage).

    Usage:
        async with AsyncSessionLocal() as session:
            ...
    """
    async with AsyncSessionLocal() as session:
        yield session


async def init_db() -> None:
    """
    Initialize database schema.

    NOTE: In production we will use Alembic migrations instead of this helper.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)