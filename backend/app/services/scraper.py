"""Main scraper orchestrator service.

Coordinates the full scrape cycle: reads active products, searches
Xianyu for each keyword, processes results through AI extraction,
saves listings to the database, and triggers price snapshot generation.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import async_session_factory
from app.models.listing import Listing
from app.models.product import Product
from app.scrapers.base import ScrapedItem
from app.scrapers.xianyu import XianyuScraper
from app.services.ai_extractor import extract_product_info
from app.services.price_analyzer import generate_snapshots

logger = logging.getLogger(__name__)


async def run_scrape_cycle() -> None:
    """Execute a full scrape cycle.

    Steps:
    1. Load all active products and their search keywords.
    2. For each keyword, scrape Xianyu listings.
    3. For each scraped listing, use AI to match to a product.
    4. Save/update listings in the database.
    5. Generate price snapshots for all affected products.
    """
    settings = get_settings()
    start_time = datetime.now(timezone.utc)
    logger.info("Starting scrape cycle at %s", start_time.isoformat())

    # Step 1: Load active products and build keyword -> candidate products mapping
    keyword_candidates: dict[str, list[dict]] = {}
    all_product_ids: set[int] = set()

    async with async_session_factory() as session:
        stmt = select(Product).where(Product.is_active.is_(True))
        result = await session.execute(stmt)
        products = result.scalars().all()

        if not products:
            logger.warning("No active products found, skipping scrape cycle")
            return

        for product in products:
            if not product.search_keywords:
                continue
            product_dict = {
                "id": product.id,
                "brand": product.brand,
                "model": product.model,
                "series": product.series,
                "reference_price": product.reference_price,
            }
            for keyword in product.search_keywords:
                keyword_candidates.setdefault(keyword, []).append(product_dict)
                all_product_ids.add(product.id)

    if not keyword_candidates:
        logger.warning("No search keywords found for any active product")
        return

    logger.info(
        "Loaded %d products with %d unique keywords",
        len(all_product_ids),
        len(keyword_candidates),
    )

    # Step 2: Scrape Xianyu for each keyword
    scraper = XianyuScraper()
    all_scraped: list[tuple[ScrapedItem, list[dict]]] = []

    try:
        for keyword, candidates in keyword_candidates.items():
            try:
                items = await scraper.search(
                    keyword=keyword,
                    page_limit=settings.SCRAPER_MAX_PAGES,
                )
                for item in items:
                    all_scraped.append((item, candidates))

                logger.info("Keyword '%s': scraped %d items", keyword, len(items))
            except Exception:
                logger.exception("Failed to scrape keyword '%s'", keyword)
                continue

            # Delay between keywords to avoid rate limiting
            await asyncio.sleep(settings.SCRAPER_REQUEST_DELAY)

    finally:
        await scraper.close()

    logger.info("Total scraped items: %d", len(all_scraped))

    if not all_scraped:
        logger.warning("No items scraped in this cycle")
        return

    # Step 3 & 4: Process through AI and save to DB
    affected_product_ids: set[int] = set()
    saved_count = 0
    updated_count = 0
    skipped_count = 0

    # Process in batches with concurrency control
    semaphore = asyncio.Semaphore(settings.SCRAPER_CONCURRENCY)

    async def process_item(item: ScrapedItem, candidates: list[dict]) -> None:
        nonlocal saved_count, updated_count, skipped_count

        async with semaphore:
            try:
                await _process_single_item(item, candidates, affected_product_ids)
            except Exception:
                logger.exception(
                    "Failed to process item xianyu_id=%s", item.xianyu_id
                )

    # Process items concurrently
    tasks = [process_item(item, candidates) for item, candidates in all_scraped]
    await asyncio.gather(*tasks, return_exceptions=True)

    # Step 5: Generate price snapshots for affected products
    if affected_product_ids:
        try:
            snapshot_count = await generate_snapshots(list(affected_product_ids))
            logger.info("Generated %d price snapshots", snapshot_count)
        except Exception:
            logger.exception("Failed to generate price snapshots")

    elapsed = (datetime.now(timezone.utc) - start_time).total_seconds()
    logger.info(
        "Scrape cycle completed in %.1f seconds. "
        "Processed %d items, affected %d products.",
        elapsed,
        len(all_scraped),
        len(affected_product_ids),
    )


async def _process_single_item(
    item: ScrapedItem,
    candidates: list[dict],
    affected_product_ids: set[int],
) -> None:
    """Process a single scraped item: AI extraction + DB save/update."""
    async with async_session_factory() as session:
        # Check if listing already exists
        existing_stmt = select(Listing).where(Listing.xianyu_id == item.xianyu_id)
        result = await session.execute(existing_stmt)
        existing = result.scalar_one_or_none()

        if existing is not None:
            # Update last_seen_at and price if changed
            existing.last_seen_at = datetime.now(timezone.utc)
            if existing.price != item.price:
                logger.debug(
                    "Price changed for xianyu_id=%s: %d -> %d",
                    item.xianyu_id,
                    existing.price,
                    item.price,
                )
                existing.price = item.price
            if existing.product_id:
                affected_product_ids.add(existing.product_id)
            await session.commit()
            return

        # New listing: run AI extraction
        extraction = await extract_product_info(
            title=item.title,
            price=item.price,
            candidate_products=candidates,
        )

        product_id = None
        condition = None
        if extraction is not None:
            product_id = extraction.product_id
            condition = extraction.condition
            if extraction.is_bundle:
                logger.info(
                    "Bundle detected for xianyu_id=%s: '%s'",
                    item.xianyu_id,
                    item.title[:60],
                )

        listing = Listing(
            xianyu_id=item.xianyu_id,
            product_id=product_id,
            title=item.title,
            price=item.price,
            condition=condition,
            seller_id=item.seller_id,
            location=item.location,
            images=item.images if item.images else None,
            raw_data=item.raw_data,
            is_sold=False,
        )
        session.add(listing)
        await session.commit()

        if product_id is not None:
            affected_product_ids.add(product_id)
            logger.debug(
                "Saved listing xianyu_id=%s -> product_id=%d",
                item.xianyu_id,
                product_id,
            )
        else:
            logger.debug(
                "Saved unmatched listing xianyu_id=%s: '%s'",
                item.xianyu_id,
                item.title[:50],
            )
