"""Price history and distribution routes."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func as sa_func
from sqlalchemy import select, case, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_redis
from app.models import Listing, PriceSnapshot, Product

router = APIRouter(prefix="/api/products", tags=["prices"])


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class PricePoint(BaseModel):
    time: datetime
    avg_price: float = Field(description="Average price in yuan")
    median_price: float = Field(description="Median price in yuan")
    min_price: float = Field(description="Min price in yuan")
    max_price: float = Field(description="Max price in yuan")
    listing_count: int


class PriceHistoryResponse(BaseModel):
    product_id: int
    days: int
    data: list[PricePoint]


class PriceBucket(BaseModel):
    range_start: float = Field(description="Bucket lower bound in yuan (inclusive)")
    range_end: float = Field(description="Bucket upper bound in yuan (exclusive)")
    count: int
    label: str = Field(description="Human-readable label, e.g. '100-200元'")


class PriceDistributionResponse(BaseModel):
    product_id: int
    total_listings: int
    buckets: list[PriceBucket]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _fen_to_yuan(fen: int | None) -> float:
    return round(fen / 100, 2) if fen is not None else 0.0


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@router.get("/{product_id}/price-history", response_model=PriceHistoryResponse)
async def price_history(
    product_id: int,
    days: int = Query(30, ge=1, le=365, description="Number of days to look back"),
    db: AsyncSession = Depends(get_db),
):
    """Return price trend time-series for a product over the given number of days."""

    # Verify product exists
    prod = (await db.execute(select(Product.id).where(Product.id == product_id))).scalar_one_or_none()
    if prod is None:
        raise HTTPException(status_code=404, detail="Product not found")

    since = datetime.now(timezone.utc) - timedelta(days=days)
    stmt = (
        select(PriceSnapshot)
        .where(
            PriceSnapshot.product_id == product_id,
            PriceSnapshot.time >= since,
        )
        .order_by(PriceSnapshot.time.asc())
    )
    result = await db.execute(stmt)
    snapshots = result.scalars().all()

    data = [
        PricePoint(
            time=s.time,
            avg_price=_fen_to_yuan(s.avg_price),
            median_price=_fen_to_yuan(s.median_price),
            min_price=_fen_to_yuan(s.min_price),
            max_price=_fen_to_yuan(s.max_price),
            listing_count=s.listing_count,
        )
        for s in snapshots
    ]
    return PriceHistoryResponse(product_id=product_id, days=days, data=data)


@router.get("/{product_id}/distribution", response_model=PriceDistributionResponse)
async def price_distribution(
    product_id: int,
    bucket_size: int = Query(100, ge=10, le=10000, description="Bucket width in yuan"),
    db: AsyncSession = Depends(get_db),
):
    """Return current price distribution by grouping active listings into price buckets.

    ``bucket_size`` is specified in **yuan** (e.g. 100 means buckets of 100 yuan width).
    """

    # Verify product exists
    prod = (await db.execute(select(Product.id).where(Product.id == product_id))).scalar_one_or_none()
    if prod is None:
        raise HTTPException(status_code=404, detail="Product not found")

    # Convert bucket_size from yuan to fen for DB math
    bucket_fen = bucket_size * 100

    # Group active (not sold) listings by price buckets
    bucket_expr = (Listing.price / bucket_fen).label("bucket")
    stmt = (
        select(
            bucket_expr,
            sa_func.count().label("cnt"),
        )
        .where(
            Listing.product_id == product_id,
            Listing.is_sold.is_(False),
        )
        .group_by("bucket")
        .order_by("bucket")
    )
    rows = (await db.execute(stmt)).all()

    total = 0
    buckets: list[PriceBucket] = []
    for row in rows:
        b = int(row.bucket)
        cnt = int(row.cnt)
        total += cnt
        range_start = b * bucket_size
        range_end = (b + 1) * bucket_size
        buckets.append(
            PriceBucket(
                range_start=float(range_start),
                range_end=float(range_end),
                count=cnt,
                label=f"{range_start}-{range_end}元",
            )
        )

    return PriceDistributionResponse(
        product_id=product_id,
        total_listings=total,
        buckets=buckets,
    )
