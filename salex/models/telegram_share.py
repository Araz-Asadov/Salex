# salex_backend/models/telegram_share.py
"""
TelegramShareLog model: logs Telegram channel shares.
"""

from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    ForeignKey,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from .base import Base


class TelegramShareLog(Base):
    """Log entries for product shares to Telegram sales channels."""

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(
        BigInteger,
        ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    product_id = Column(
        BigInteger,
        ForeignKey("product.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    channel_id = Column(BigInteger, nullable=False, index=True)
    message_id = Column(BigInteger, nullable=True)
    status = Column(String(20), nullable=False, server_default="success")
    error_message = Column(Text, nullable=True)
    shared_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    user = relationship("User", back_populates="telegram_share_logs")
    product = relationship("Product")