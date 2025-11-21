# salex_backend/models/product.py
"""
Product-related models: Product, ProductImage, ProductPlatformListing.
"""

from sqlalchemy import (
    ARRAY,
    BigInteger,
    Column,
    Date,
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


class Product(Base):
    """User-created product/listing draft/published state."""

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(
        BigInteger,
        ForeignKey("user.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(255), nullable=True)
    price = Column(Numeric(12, 2), nullable=True)
    currency = Column(String(10), nullable=True)
    condition = Column(String(50), nullable=True)
    location = Column(String(255), nullable=True)
    status = Column(String(20), nullable=False, server_default="draft", index=True)
    target_platforms = Column(ARRAY(String), nullable=True)

    last_publish_at = Column(DateTime(timezone=True), nullable=True)
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    user = relationship("User", back_populates="products")
    images = relationship("ProductImage", back_populates="product", cascade="all, delete-orphan")
    platform_listings = relationship(
        "ProductPlatformListing",
        back_populates="product",
        cascade="all, delete-orphan",
    )


class ProductImage(Base):
    """Images belonging to a product."""

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    product_id = Column(
        BigInteger,
        ForeignKey("product.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    url = Column(Text, nullable=False)
    position = Column(BigInteger, nullable=False, server_default="0")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    product = relationship("Product", back_populates="images")


class ProductPlatformListing(Base):
    """Listing of a product on a specific marketplace platform."""

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    product_id = Column(
        BigInteger,
        ForeignKey("product.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    platform = Column(String(20), nullable=False, index=True)
    external_id = Column(String(255), nullable=True)
    url = Column(Text, nullable=True)
    status = Column(String(20), nullable=False, server_default="published")
    published_at = Column(DateTime(timezone=True), nullable=True)
    raw_response = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    product = relationship("Product", back_populates="platform_listings")