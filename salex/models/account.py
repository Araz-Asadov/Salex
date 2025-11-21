# salex_backend/models/account.py
"""
Account model: marketplace accounts (accounts).
"""

from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    ForeignKey,
    JSON,
    String,
    func,
)
from sqlalchemy.orm import relationship

from .base import Base


class Account(Base):
    """Marketplace account for a user (Tap.az or Lalafo)."""

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(
        BigInteger,
        ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    platform = Column(String(20), nullable=False)  # tapaz, lalafo
    login = Column(String(255), nullable=False)
    password_encrypted = Column(String, nullable=True)
    status = Column(String(20), nullable=False, server_default="active")
    meta = Column(JSON, nullable=True)

    last_synced_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    user = relationship("User", back_populates="accounts")