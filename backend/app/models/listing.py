from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import (
    ARRAY,
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.models import Base

if TYPE_CHECKING:
    from app.models.product import Product


class Listing(Base):
    __tablename__ = "listings"

    __table_args__ = (
        Index("ix_listings_product_id", "product_id"),
        Index("ix_listings_xianyu_id", "xianyu_id", unique=True),
        Index("ix_listings_seller_id", "seller_id"),
        Index("ix_listings_first_seen_at", "first_seen_at"),
        Index("ix_listings_is_sold", "is_sold"),
        Index("ix_listings_product_sold", "product_id", "is_sold"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    xianyu_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    product_id: Mapped[int | None] = mapped_column(
        ForeignKey("products.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    price: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="Price in fen (cents)"
    )
    condition: Mapped[str | None] = mapped_column(String(32), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    seller_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    location: Mapped[str | None] = mapped_column(String(128), nullable=True)
    images: Mapped[list[str] | None] = mapped_column(
        ARRAY(String(512)), nullable=True
    )
    raw_data: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    is_sold: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    first_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    last_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    product: Mapped["Product | None"] = relationship(
        "Product", back_populates="listings", lazy="joined"
    )

    def __repr__(self) -> str:
        return f"<Listing(id={self.id}, xianyu_id='{self.xianyu_id}', price={self.price})>"
