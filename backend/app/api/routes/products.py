"""Product detail route."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func as sa_func
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models import PriceSnapshot, Product

router = APIRouter(prefix="/api/products", tags=["products"])


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class PriceStatsOut(BaseModel):
    avg_price: float | None = Field(None, description="Average price in yuan")
    median_price: float | None = Field(None, description="Median price in yuan")
    min_price: float | None = Field(None, description="Min price in yuan")
    max_price: float | None = Field(None, description="Max price in yuan")
    p25_price: float | None = Field(None, description="25th percentile in yuan")
    p75_price: float | None = Field(None, description="75th percentile in yuan")
    listing_count: int = 0
    new_listing_count: int = 0
    sold_count: int = 0
    snapshot_time: datetime | None = None


class CategoryInfo(BaseModel):
    id: int
    slug: str
    name: str

    model_config = {"from_attributes": True}


class ProductDetailOut(BaseModel):
    id: int
    brand: str
    model: str
    series: str | None = None
    search_keywords: list[str] | None = None
    spec_json: dict[str, Any] | None = None
    reference_price: float | None = Field(None, description="Reference price in yuan")
    is_active: bool
    created_at: datetime
    category: CategoryInfo | None = None
    latest_price: PriceStatsOut | None = None

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _fen_to_yuan(fen: int | None) -> float | None:
    return round(fen / 100, 2) if fen is not None else None


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@router.get("/{product_id}", response_model=ProductDetailOut)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get product detail with the latest price snapshot statistics."""

    stmt = select(Product).where(Product.id == product_id)
    result = await db.execute(stmt)
    product = result.scalar_one_or_none()
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    # Latest snapshot
    snap_stmt = (
        select(PriceSnapshot)
        .where(PriceSnapshot.product_id == product_id)
        .order_by(PriceSnapshot.time.desc())
        .limit(1)
    )
    snap = (await db.execute(snap_stmt)).scalar_one_or_none()

    latest_price = None
    if snap:
        latest_price = PriceStatsOut(
            avg_price=_fen_to_yuan(snap.avg_price),
            median_price=_fen_to_yuan(snap.median_price),
            min_price=_fen_to_yuan(snap.min_price),
            max_price=_fen_to_yuan(snap.max_price),
            p25_price=_fen_to_yuan(snap.p25_price),
            p75_price=_fen_to_yuan(snap.p75_price),
            listing_count=snap.listing_count,
            new_listing_count=snap.new_listing_count,
            sold_count=snap.sold_count,
            snapshot_time=snap.time,
        )

    cat_info = None
    if product.category:
        cat_info = CategoryInfo(
            id=product.category.id,
            slug=product.category.slug,
            name=product.category.name,
        )

    return ProductDetailOut(
        id=product.id,
        brand=product.brand,
        model=product.model,
        series=product.series,
        search_keywords=product.search_keywords,
        spec_json=product.spec_json,
        reference_price=_fen_to_yuan(product.reference_price),
        is_active=product.is_active,
        created_at=product.created_at,
        category=cat_info,
        latest_price=latest_price,
    )
