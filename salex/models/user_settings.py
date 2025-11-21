# salex_backend/models/user_settings.py
"""
UserSettings model: per-user default preferences.
"""

from sqlalchemy import ARRAY, BigInteger, Boolean, Column, DateTime, ForeignKey, String, func
from sqlalchemy.orm import relationship

from .base import Base


class UserSettings(Base):
    """User-level default preferences and configuration."""

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(
        BigInteger,
        ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    default_platforms = Column(ARRAY(String), nullable=True)
    default_location = Column(String(255), nullable=True)
    auto_share_to_channels = Column(Boolean, nullable=False, server_default="false")
    timezone = Column(String(50), nullable=True)
    notification_language = Column(String(10), nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    user = relationship("User", back_populates="settings")