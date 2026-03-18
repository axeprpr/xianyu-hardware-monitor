"""Listing routes – paginated listings for a product."""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func as sa_func
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models import Listing, Product

router = APIRouter(prefix="/api/products", tags=["listings"])


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class ListingOut(BaseModel):
    id: int
    xianyu_id: str
    title: str
    price: float = Field(description="Price in yuan")
    condition: str | None = None
    description: str | None = None
    seller_id: str | None = None
    location: str | None = None
    images: list[str] | None = None
    is_sold: bool
    first_seen_at: datetime
    last_seen_at: datetime

    model_config = {"from_attributes": True}


class ListingListResponse(BaseModel):
    items: list[ListingOut]
    total: int
    page: int
    page_size: int


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _fen_to_yuan(fen: int | None) -> float:
    return round(fen / 100, 2) if fen is not None else 0.0


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@router.get("/{product_id}/listings", response_model=ListingListResponse)
async def list_product_listings(
    product_id: int,
    sort_by: str = Query("time", description="Sort field: price | time"),
    order: str = Query("desc", description="Sort order: asc | desc"),
    is_sold: bool | None = Query(None, description="Filter by sold status"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Return paginated listings for a given product, sortable by price or time."""

    # Verify product exists
    prod = (await db.execute(select(Product.id).where(Product.id == product_id))).scalar_one_or_none()
    if prod is None:
        raise HTTPException(status_code=404, detail="Product not found")

    # Base query
    base = select(Listing).where(Listing.product_id == product_id)
    if is_sold is not None:
        base = base.where(Listing.is_sold == is_sold)

    # Count
    count_stmt = select(sa_func.count()).select_from(base.subquery())
    total = (await db.execute(count_stmt)).scalar() or 0

    # Ordering
    if sort_by == "price":
        order_col = Listing.price
    else:
        order_col = Listing.first_seen_at

    if order == "asc":
        base = base.order_by(order_col.asc())
    else:
        base = base.order_by(order_col.desc())

    # Pagination
    base = base.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(base)
    listings = result.scalars().all()

    items = [
        ListingOut(
            id=lst.id,
            xianyu_id=lst.xianyu_id,
            title=lst.title,
            price=_fen_to_yuan(lst.price),
            condition=lst.condition,
            description=lst.description,
            seller_id=lst.seller_id,
            location=lst.location,
            images=lst.images,
            is_sold=lst.is_sold,
            first_seen_at=lst.first_seen_at,
            last_seen_at=lst.last_seen_at,
        )
        for lst in listings
    ]

    return ListingListResponse(items=items, total=total, page=page, page_size=page_size)
