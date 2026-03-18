from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base


class PriceSnapshot(Base):
    __tablename__ = "price_snapshots"

    __table_args__ = (
        Index("ix_price_snapshots_product_time", "product_id", "time"),
        Index("ix_price_snapshots_time", "time"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, comment="Snapshot timestamp"
    )
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), nullable=False
    )
    avg_price: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="Average price in fen"
    )
    median_price: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="Median price in fen"
    )
    min_price: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="Minimum price in fen"
    )
    max_price: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="Maximum price in fen"
    )
    p25_price: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="25th percentile price in fen"
    )
    p75_price: Mapped[int] = mapped_column(
        Integer, nullable=False, comment="75th percentile price in fen"
    )
    listing_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="Total active listings"
    )
    new_listing_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="New listings since last snapshot"
    )
    sold_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="Sold listings since last snapshot"
    )

    def __repr__(self) -> str:
        return (
            f"<PriceSnapshot(product_id={self.product_id}, time={self.time}, "
            f"avg={self.avg_price}, count={self.listing_count})>"
        )
