"""Price analysis service for generating snapshots and tracking trends.

Calculates statistical price metrics from active listings and persists
them as PriceSnapshot records for historical tracking.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session_factory
from app.models.listing import Listing
from app.models.price_record import PriceSnapshot

logger = logging.getLogger(__name__)


def _percentile(sorted_values: list[int], pct: float) -> int:
    """Calculate percentile from a sorted list without numpy.

    Uses the linear interpolation method.

    Args:
        sorted_values: Pre-sorted list of integer values.
        pct: Percentile to calculate (0-100).

    Returns:
        The percentile value as an integer.
    """
    if not sorted_values:
        return 0

    n = len(sorted_values)
    if n == 1:
        return sorted_values[0]

    # Compute the rank (0-indexed fractional position)
    rank = (pct / 100.0) * (n - 1)
    lower_idx = int(rank)
    upper_idx = lower_idx + 1
    fraction = rank - lower_idx

    if upper_idx >= n:
        return sorted_values[-1]

    return int(
        sorted_values[lower_idx] + fraction * (sorted_values[upper_idx] - sorted_values[lower_idx])
    )


async def generate_snapshots(product_ids: list[int]) -> int:
    """Generate price snapshots for the given product IDs.

    Calculates avg, median, min, max, p25, p75, and listing counts
    from current active (unsold) listings, then writes a PriceSnapshot row.

    Args:
        product_ids: List of product IDs to generate snapshots for.

    Returns:
        Number of snapshots created.
    """
    if not product_ids:
        logger.info("No product IDs provided for snapshot generation")
        return 0

    now = datetime.now(timezone.utc)
    created_count = 0

    async with async_session_factory() as session:
        for product_id in product_ids:
            try:
                await _generate_single_snapshot(session, product_id, now)
                created_count += 1
            except Exception:
                logger.exception(
                    "Failed to generate snapshot for product_id=%d", product_id
                )
                continue

        await session.commit()

    logger.info("Created %d price snapshots for %d products", created_count, len(product_ids))
    return created_count


async def _generate_single_snapshot(
    session: AsyncSession,
    product_id: int,
    snapshot_time: datetime,
) -> None:
    """Generate a single price snapshot for one product."""
    # Fetch all active (unsold) listing prices for the product
    stmt = (
        select(Listing.price)
        .where(
            and_(
                Listing.product_id == product_id,
                Listing.is_sold.is_(False),
            )
        )
        .order_by(Listing.price)
    )
    result = await session.execute(stmt)
    prices = [row[0] for row in result.fetchall()]

    if not prices:
        logger.debug("No active listings for product_id=%d, skipping snapshot", product_id)
        return

    prices.sort()
    listing_count = len(prices)
    total = sum(prices)
    avg_price = total // listing_count
    min_price = prices[0]
    max_price = prices[-1]
    median_price = _percentile(prices, 50)
    p25_price = _percentile(prices, 25)
    p75_price = _percentile(prices, 75)

    # Count new listings since last snapshot
    last_snapshot_stmt = (
        select(PriceSnapshot.time)
        .where(PriceSnapshot.product_id == product_id)
        .order_by(PriceSnapshot.time.desc())
        .limit(1)
    )
    last_result = await session.execute(last_snapshot_stmt)
    last_snapshot_row = last_result.first()
    last_snapshot_time = last_snapshot_row[0] if last_snapshot_row else None

    new_listing_count = 0
    sold_count = 0
    if last_snapshot_time:
        # Count listings first seen since last snapshot
        new_stmt = select(Listing.id).where(
            and_(
                Listing.product_id == product_id,
                Listing.first_seen_at > last_snapshot_time,
            )
        )
        new_result = await session.execute(new_stmt)
        new_listing_count = len(new_result.fetchall())

        # Count listings sold since last snapshot
        sold_stmt = select(Listing.id).where(
            and_(
                Listing.product_id == product_id,
                Listing.is_sold.is_(True),
                Listing.last_seen_at > last_snapshot_time,
            )
        )
        sold_result = await session.execute(sold_stmt)
        sold_count = len(sold_result.fetchall())

    snapshot = PriceSnapshot(
        time=snapshot_time,
        product_id=product_id,
        avg_price=avg_price,
        median_price=median_price,
        min_price=min_price,
        max_price=max_price,
        p25_price=p25_price,
        p75_price=p75_price,
        listing_count=listing_count,
        new_listing_count=new_listing_count,
        sold_count=sold_count,
    )
    session.add(snapshot)

    logger.debug(
        "Snapshot product_id=%d: avg=%d median=%d count=%d",
        product_id,
        avg_price,
        median_price,
        listing_count,
    )


async def get_price_change(product_id: int, days: int = 7) -> float | None:
    """Calculate the price change percentage over the last N days.

    Args:
        product_id: The product to analyze.
        days: Number of days to look back.

    Returns:
        Percentage change (e.g. -5.2 means 5.2% decrease), or None if
        insufficient data.
    """
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=days)

    async with async_session_factory() as session:
        # Latest snapshot
        latest_stmt = (
            select(PriceSnapshot.avg_price)
            .where(PriceSnapshot.product_id == product_id)
            .order_by(PriceSnapshot.time.desc())
            .limit(1)
        )
        latest_result = await session.execute(latest_stmt)
        latest_row = latest_result.first()

        if not latest_row:
            return None

        current_price = latest_row[0]

        # Snapshot closest to the cutoff time
        historical_stmt = (
            select(PriceSnapshot.avg_price)
            .where(
                and_(
                    PriceSnapshot.product_id == product_id,
                    PriceSnapshot.time <= cutoff,
                )
            )
            .order_by(PriceSnapshot.time.desc())
            .limit(1)
        )
        historical_result = await session.execute(historical_stmt)
        historical_row = historical_result.first()

        if not historical_row:
            return None

        old_price = historical_row[0]

        if old_price == 0:
            return None

        change_pct = ((current_price - old_price) / old_price) * 100.0
        return round(change_pct, 2)
