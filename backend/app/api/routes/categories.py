"""Category routes – list categories and products within a category."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_db, get_redis
from app.models import Category, Listing, PriceSnapshot, Product

router = APIRouter(prefix="/api/categories", tags=["categories"])


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class CategoryOut(BaseModel):
    id: int
    slug: str
    name: str
    icon: str | None = None
    sort_order: int
    product_count: int = 0

    model_config = {"from_attributes": True}


class LatestPriceInfo(BaseModel):
    avg_price: float | None = Field(None, description="Average price in yuan")
    median_price: float | None = Field(None, description="Median price in yuan")
    min_price: float | None = Field(None, description="Min price in yuan")
    max_price: float | None = Field(None, description="Max price in yuan")
    listing_count: int = 0
    snapshot_time: datetime | None = None


class ProductBrief(BaseModel):
    id: int
    brand: str
    model: str
    series: str | None = None
    reference_price: float | None = Field(None, description="Reference price in yuan")
    is_active: bool
    latest_price: LatestPriceInfo | None = None

    model_config = {"from_attributes": True}


class ProductListResponse(BaseModel):
    items: list[ProductBrief]
    total: int
    page: int
    page_size: int


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _fen_to_yuan(fen: int | None) -> float | None:
    """Convert fen (cents) to yuan, returning None when input is None."""
    return round(fen / 100, 2) if fen is not None else None


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@router.get("", response_model=list[CategoryOut])
async def list_categories(
    db: AsyncSession = Depends(get_db),
):
    """Return all categories ordered by ``sort_order``."""
    stmt = select(Category).order_by(Category.sort_order)
    result = await db.execute(stmt)
    categories = result.scalars().all()

    out: list[CategoryOut] = []
    for cat in categories:
        # Count products eagerly loaded via selectin
        product_count = len(cat.products) if cat.products else 0
        out.append(
            CategoryOut(
                id=cat.id,
                slug=cat.slug,
                name=cat.name,
                icon=cat.icon,
                sort_order=cat.sort_order,
                product_count=product_count,
            )
        )
    return out


@router.get("/{slug}/products", response_model=ProductListResponse)
async def list_products_in_category(
    slug: str,
    brand: str | None = Query(None, description="Filter by brand"),
    series: str | None = Query(None, description="Filter by series"),
    sort_by: str = Query("model", description="Sort field: model | price | listing_count"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List products in a category with optional filters and latest price snapshot."""

    # Resolve category
    cat_stmt = select(Category).where(Category.slug == slug)
    cat_result = await db.execute(cat_stmt)
    category = cat_result.scalar_one_or_none()
    if category is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"Category '{slug}' not found")

    # Build product query
    stmt = select(Product).where(
        Product.category_id == category.id,
        Product.is_active.is_(True),
    )
    if brand:
        stmt = stmt.where(Product.brand == brand)
    if series:
        stmt = stmt.where(Product.series == series)

    # Count total before pagination
    from sqlalchemy import func as sa_func

    count_stmt = select(sa_func.count()).select_from(stmt.subquery())
    total = (await db.execute(count_stmt)).scalar() or 0

    # Ordering
    if sort_by == "brand":
        stmt = stmt.order_by(Product.brand, Product.model)
    else:
        stmt = stmt.order_by(Product.brand, Product.model)

    # Pagination
    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    products = result.scalars().all()

    # Fetch latest snapshot for each product in one query
    product_ids = [p.id for p in products]
    latest_snapshots: dict[int, PriceSnapshot] = {}
    if product_ids:
        # Subquery: latest snapshot time per product
        sub = (
            select(
                PriceSnapshot.product_id,
                sa_func.max(PriceSnapshot.time).label("max_time"),
            )
            .where(PriceSnapshot.product_id.in_(product_ids))
            .group_by(PriceSnapshot.product_id)
            .subquery()
        )
        snap_stmt = (
            select(PriceSnapshot)
            .join(
                sub,
                (PriceSnapshot.product_id == sub.c.product_id)
                & (PriceSnapshot.time == sub.c.max_time),
            )
        )
        snap_result = await db.execute(snap_stmt)
        for snap in snap_result.scalars().all():
            latest_snapshots[snap.product_id] = snap

    items: list[ProductBrief] = []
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
        items.append(
            ProductBrief(
                id=p.id,
                brand=p.brand,
                model=p.model,
                series=p.series,
                reference_price=_fen_to_yuan(p.reference_price),
                is_active=p.is_active,
                latest_price=latest_price,
            )
        )

    # Sort by price or listing_count if requested (post-fetch sort)
    if sort_by == "price":
        items.sort(
            key=lambda x: x.latest_price.avg_price if x.latest_price and x.latest_price.avg_price else float("inf")
        )
    elif sort_by == "listing_count":
        items.sort(
            key=lambda x: x.latest_price.listing_count if x.latest_price else 0,
            reverse=True,
        )

    return ProductListResponse(items=items, total=total, page=page, page_size=page_size)
