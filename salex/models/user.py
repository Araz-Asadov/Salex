# salex_backend/models/user.py
"""
User model: Telegram users table (users).
"""

from sqlalchemy import BigInteger, Boolean, Column, DateTime, String, func
from sqlalchemy.orm import relationship

from .base import Base


class User(Base):
    """Telegram user."""

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    telegram_id = Column(BigInteger, nullable=False, unique=True, index=True)
    username = Column(String(255), nullable=True, index=True)
    first_name = Column(String(255), nullable=True)
    last_name = Column(String(255), nullable=True)
    language_code = Column(String(10), nullable=True)
    is_blocked = Column(Boolean, nullable=False, server_default="false")

    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    # Relationships
    accounts = relationship("Account", back_populates="user")
    products = relationship("Product", back_populates="user")
    user_packages = relationship("UserPackage", back_populates="user")
    daily_usages = relationship("DailyUsage", back_populates="user")
    ai_logs = relationship("AiLog", back_populates="user")
    telegram_share_logs = relationship("TelegramShareLog", back_populates="user")
    settings = relationship("UserSettings", back_populates="user", uselist=False)