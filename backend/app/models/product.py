from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any, List

from sqlalchemy import (
    ARRAY,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.models import Base

if TYPE_CHECKING:
    from app.models.category import Category
    from app.models.listing import Listing


class Product(Base):
    __tablename__ = "products"

    __table_args__ = (
        UniqueConstraint("brand", "model", name="uq_products_brand_model"),
        Index("ix_products_category_id", "category_id"),
        Index("ix_products_brand", "brand"),
        Index("ix_products_is_active", "is_active"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False
    )
    brand: Mapped[str] = mapped_column(String(64), nullable=False)
    model: Mapped[str] = mapped_column(String(128), nullable=False)
    series: Mapped[str | None] = mapped_column(String(64), nullable=True)
    search_keywords: Mapped[list[str] | None] = mapped_column(
        ARRAY(String(128)), nullable=True
    )
    spec_json: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    reference_price: Mapped[int | None] = mapped_column(
        Integer, nullable=True, comment="Reference price in fen (cents)"
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    category: Mapped["Category"] = relationship(
        "Category", back_populates="products", lazy="joined"
    )
    listings: Mapped[List["Listing"]] = relationship(
        "Listing", back_populates="product", lazy="noload"
    )

    def __repr__(self) -> str:
        return f"<Product(id={self.id}, brand='{self.brand}', model='{self.model}')>"
