# salex_backend/models/ai_log.py
"""
AiLog model: logs AI description and price analysis calls.
"""

from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    ForeignKey,
    JSON,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from .base import Base


class AiLog(Base):
    """Log entries for AI calls (description and price analysis)."""

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(
        BigInteger,
        ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    product_id = Column(
        BigInteger,
        ForeignKey("product.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    operation = Column(String(20), nullable=False)  # description, price
    request_payload = Column(JSON, nullable=False)
    response_payload = Column(JSON, nullable=True)
    suggested_description = Column(Text, nullable=True)
    suggested_price = Column(Numeric(12, 2), nullable=True)
    status = Column(String(20), nullable=False, server_default="success")
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    user = relationship("User", back_populates="ai_logs")
    product = relationship("Product")