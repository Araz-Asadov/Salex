# salex_backend/models/usage.py
"""
DailyUsage model: daily publish counters per user.
"""

from sqlalchemy import BigInteger, Column, Date, DateTime, ForeignKey, Integer, func
from sqlalchemy.orm import relationship

from .base import Base


class DailyUsage(Base):
    """Tracks daily publish counts per user for limit enforcement."""

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(
        BigInteger,
        ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    usage_date = Column(Date, nullable=False, index=True)
    published_count = Column(Integer, nullable=False, server_default="0")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    user = relationship("User", back_populates="daily_usages")