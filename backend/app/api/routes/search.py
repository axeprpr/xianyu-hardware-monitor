"""Search route – full-text search across products."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func as sa_func
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models import PriceSnapshot, Product

router = APIRouter(prefix="/api/search", tags=["search"])


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class LatestPriceInfo(BaseModel):
    avg_price: float | None = Field(None, description="Average price in yuan")
    median_price: float | None = Field(None, description="Median price in yuan")
    min_price: float | None = Field(None, description="Min price in yuan")
    max_price: float | None = Field(None, description="Max price in yuan")
    listing_count: int = 0
    snapshot_time: datetime | None = None


class SearchResultItem(BaseModel):
    id: int
    brand: str
    model: str
    series: str | None = None
    category_name: str | None = None
    reference_price: float | None = Field(None, description="Reference price in yuan")
    latest_price: LatestPriceInfo | None = None

    model_config = {"from_attributes": True}


class SearchResponse(BaseModel):
    q: str
    total: int
    items: list[SearchResultItem]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _fen_to_yuan(fen: int | None) -> float | None:
    return round(fen / 100, 2) if fen is not None else None


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@router.get("", response_model=SearchResponse)
async def search_products(
    q: str = Query(..., min_length=1, max_length=100, description="Search query"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Search products by model name, brand, or search_keywords.

    Returns matching products with their latest price snapshot info.
    """

    like_pattern = f"%{q}%"

    stmt = (
        select(Product)
        .where(
            Product.is_active.is_(True),
            or_(
                Product.model.ilike(like_pattern),
                Product.brand.ilike(like_pattern),
                Product.series.ilike(like_pattern),
                Product.search_keywords.any(q),
            ),
        )
        .order_by(Product.brand, Product.model)
    )

    # Count
    count_stmt = select(sa_func.count()).select_from(stmt.subquery())
    total = (await db.execute(count_stmt)).scalar() or 0

    # Paginate
    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    products = (await db.execute(stmt)).scalars().all()

    # Batch-fetch latest snapshots
    product_ids = [p.id for p in products]
    latest_snapshots: dict[int, PriceSnapshot] = {}
    if product_ids:
        sub = (
            select(
                PriceSnapshot.product_id,
                sa_func.max(PriceSnapshot.time).label("max_time"),
            )
            .where(PriceSnapshot.product_id.in_(product_ids))
            .group_by(PriceSnapshot.product_id)
            .subquery()
        )
        snap_stmt = select(PriceSnapshot).join(
            sub,
            (PriceSnapshot.product_id == sub.c.product_id)
            & (PriceSnapshot.time == sub.c.max_time),
        )
        for snap in (await db.execute(snap_stmt)).scalars().all():
            latest_snapshots[snap.product_id] = snap

    items: list[SearchResultItem] = []
    for p in products:
        snap = latest_snapshots.get(p.id)
        latest_price = None
        if snap:
            latest_price = LatestPriceInfo(
                avg_price=_fen_to_yuan(snap.avg_price),
                median_price=_fen_to_yuan(snap.median_price),
                min_price=_fen_to_yuan(snap.min_price),
                max_price=_fen_to_yuan(snap.max_price),
                listing_count=snap.listing_count,
                snapshot_time=snap.time,
            )
        cat_name = p.category.name if p.category else None
        items.append(
            SearchResultItem(
                id=p.id,
                brand=p.brand,
                model=p.model,
                series=p.series,
                category_name=cat_name,
                reference_price=_fen_to_yuan(p.reference_price),
                latest_price=latest_price,
            )
        )

    return SearchResponse(q=q, total=total, items=items)
