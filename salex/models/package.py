# salex_backend/models/package.py
"""
Package & UserPackage models.
"""

from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import relationship

from .base import Base


class Package(Base):
    """Subscription/package definition (basic, premium, etc.)."""

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    code = Column(String(50), nullable=False, unique=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(String, nullable=True)
    daily_limit = Column(Integer, nullable=True)  # NULL = unlimited
    is_ai_enabled = Column(Boolean, nullable=False, server_default="false")
    is_telegram_share_enabled = Column(Boolean, nullable=False, server_default="false")
    price = Column(Numeric(12, 2), nullable=True)
    currency = Column(String(10), nullable=True)
    is_active = Column(Boolean, nullable=False, server_default="true")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    user_packages = relationship("UserPackage", back_populates="package")


class UserPackage(Base):
    """User's assigned package (active subscription)."""

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(
        BigInteger,
        ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    package_id = Column(
        BigInteger,
        ForeignKey("package.id", ondelete="RESTRICT"),
        nullable=False,
    )
    started_at = Column(DateTime(timezone=True), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    is_active = Column(Boolean, nullable=False, server_default="true")
    meta = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    user = relationship("User", back_populates="user_packages")
    package = relationship("Package", back_populates="user_packages")