"""Dashboard routes – overview, top drops, and trending products."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import func as sa_func
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_redis
from app.models import Listing, PriceSnapshot, Product

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class OverviewResponse(BaseModel):
    total_products: int
    active_products: int
    today_listings: int
    avg_price_change_pct: float | None = Field(
        None, description="Overall average price change percentage vs previous snapshot"
    )


class PriceDropItem(BaseModel):
    product_id: int
    brand: str
    model: str
    series: str | None = None
    previous_avg_price: float = Field(description="Previous avg price in yuan")
    current_avg_price: float = Field(description="Current avg price in yuan")
    drop_yuan: float = Field(description="Absolute drop in yuan")
    drop_pct: float = Field(description="Drop percentage")


class TopDropsResponse(BaseModel):
    items: list[PriceDropItem]


class TrendingItem(BaseModel):
    product_id: int
    brand: str
    model: str
    series: str | None = None
    listing_count: int
    avg_price: float = Field(description="Average price in yuan")


class TrendingResponse(BaseModel):
    items: list[TrendingItem]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _fen_to_yuan(fen: int | None) -> float:
    return round(fen / 100, 2) if fen is not None else 0.0


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@router.get("/overview", response_model=OverviewResponse)
async def dashboard_overview(
    db: AsyncSession = Depends(get_db),
):
    """Return high-level dashboard metrics."""

    # Total and active products
    total_products = (
        await db.execute(select(sa_func.count()).select_from(Product))
    ).scalar() or 0

    active_products = (
        await db.execute(
            select(sa_func.count()).select_from(
                select(Product.id).where(Product.is_active.is_(True)).subquery()
            )
        )
    ).scalar() or 0

    # Today's new listings
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    today_listings = (
        await db.execute(
            select(sa_func.count()).select_from(
                select(Listing.id)
                .where(Listing.first_seen_at >= today_start)
                .subquery()
            )
        )
    ).scalar() or 0

    # Overall average price change: compare the two most recent snapshot times
    # Get the two most recent distinct snapshot times
    recent_times_stmt = (
        select(PriceSnapshot.time)
        .distinct()
        .order_by(PriceSnapshot.time.desc())
        .limit(2)
    )
    recent_times = (await db.execute(recent_times_stmt)).scalars().all()

    avg_price_change_pct: float | None = None
    if len(recent_times) == 2:
        latest_time, prev_time = recent_times[0], recent_times[1]

        # Average of avg_price across all products at each time
        latest_avg = (
            await db.execute(
                select(sa_func.avg(PriceSnapshot.avg_price)).where(
                    PriceSnapshot.time == latest_time
                )
            )
        ).scalar()
        prev_avg = (
            await db.execute(
                select(sa_func.avg(PriceSnapshot.avg_price)).where(
                    PriceSnapshot.time == prev_time
                )
            )
        ).scalar()

        if prev_avg and latest_avg and prev_avg > 0:
            avg_price_change_pct = round(
                ((latest_avg - prev_avg) / prev_avg) * 100, 2
            )

    return OverviewResponse(
        total_products=total_products,
        active_products=active_products,
        today_listings=today_listings,
        avg_price_change_pct=avg_price_change_pct,
    )


@router.get("/top-drops", response_model=TopDropsResponse)
async def dashboard_top_drops(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Return products with the biggest price drops between the latest two snapshots."""

    # Get the two most recent distinct snapshot times
    recent_times_stmt = (
        select(PriceSnapshot.time)
        .distinct()
        .order_by(PriceSnapshot.time.desc())
        .limit(2)
    )
    recent_times = (await db.execute(recent_times_stmt)).scalars().all()

    if len(recent_times) < 2:
        return TopDropsResponse(items=[])

    latest_time, prev_time = recent_times[0], recent_times[1]

    # Subqueries for current and previous snapshots
    curr = (
        select(
            PriceSnapshot.product_id,
            PriceSnapshot.avg_price.label("curr_avg"),
        )
        .where(PriceSnapshot.time == latest_time)
        .subquery("curr")
    )
    prev = (
        select(
            PriceSnapshot.product_id,
            PriceSnapshot.avg_price.label("prev_avg"),
        )
        .where(PriceSnapshot.time == prev_time)
        .subquery("prev")
    )

    # Join and compute drop
    stmt = (
        select(
            Product.id,
            Product.brand,
            Product.model,
            Product.series,
            prev.c.prev_avg,
            curr.c.curr_avg,
        )
        .join(curr, Product.id == curr.c.product_id)
        .join(prev, Product.id == prev.c.product_id)
        .where(prev.c.prev_avg > curr.c.curr_avg)  # only drops
        .order_by((prev.c.prev_avg - curr.c.curr_avg).desc())
        .limit(limit)
    )

    rows = (await db.execute(stmt)).all()

    items: list[PriceDropItem] = []
    for row in rows:
        prev_yuan = _fen_to_yuan(row.prev_avg)
        curr_yuan = _fen_to_yuan(row.curr_avg)
        drop = round(prev_yuan - curr_yuan, 2)
        drop_pct = round((drop / prev_yuan) * 100, 2) if prev_yuan > 0 else 0.0
        items.append(
            PriceDropItem(
                product_id=row.id,
                brand=row.brand,
                model=row.model,
                series=row.series,
                previous_avg_price=prev_yuan,
                current_avg_price=curr_yuan,
                drop_yuan=drop,
                drop_pct=drop_pct,
            )
        )

    return TopDropsResponse(items=items)


@router.get("/trending", response_model=TrendingResponse)
async def dashboard_trending(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Return top products by listing_count in the latest snapshot."""

    # Get latest snapshot time
    latest_time = (
        await db.execute(
            select(sa_func.max(PriceSnapshot.time))
        )
    ).scalar()

    if latest_time is None:
        return TrendingResponse(items=[])

    stmt = (
        select(
            Product.id,
            Product.brand,
            Product.model,
            Product.series,
            PriceSnapshot.listing_count,
            PriceSnapshot.avg_price,
        )
        .join(PriceSnapshot, Product.id == PriceSnapshot.product_id)
        .where(PriceSnapshot.time == latest_time)
        .order_by(PriceSnapshot.listing_count.desc())
        .limit(limit)
    )
    rows = (await db.execute(stmt)).all()

    items = [
        TrendingItem(
            product_id=row.id,
            brand=row.brand,
            model=row.model,
            series=row.series,
            listing_count=row.listing_count,
            avg_price=_fen_to_yuan(row.avg_price),
        )
        for row in rows
    ]

    return TrendingResponse(items=items)
