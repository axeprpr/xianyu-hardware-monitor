"""APScheduler-based task scheduler for periodic scraping.

Manages the lifecycle of the async scheduler and schedules the
scrape cycle at the configured interval.
"""

from __future__ import annotations

import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.config import get_settings

logger = logging.getLogger(__name__)

_scheduler: AsyncIOScheduler | None = None


async def _run_scrape_job() -> None:
    """Wrapper that imports and runs the scrape cycle.

    Imported lazily to avoid circular imports and to ensure the
    event loop is running when the scraper module initializes.
    """
    from app.services.scraper import run_scrape_cycle

    try:
        await run_scrape_cycle()
    except Exception:
        logger.exception("Scrape cycle failed")


def start_scheduler() -> AsyncIOScheduler:
    """Create and start the async scheduler.

    Schedules the scrape cycle to run at the configured interval.

    Returns:
        The running scheduler instance.
    """
    global _scheduler

    if _scheduler is not None and _scheduler.running:
        logger.warning("Scheduler is already running")
        return _scheduler

    settings = get_settings()

    _scheduler = AsyncIOScheduler(
        job_defaults={
            "coalesce": True,
            "max_instances": 1,
            "misfire_grace_time": 300,
        }
    )

    _scheduler.add_job(
        _run_scrape_job,
        trigger=IntervalTrigger(minutes=settings.SCRAPER_INTERVAL_MINUTES),
        id="scrape_cycle",
        name="Xianyu Hardware Scrape Cycle",
        replace_existing=True,
    )

    _scheduler.start()
    logger.info(
        "Scheduler started: scrape cycle every %d minutes",
        settings.SCRAPER_INTERVAL_MINUTES,
    )

    return _scheduler


def stop_scheduler() -> None:
    """Gracefully shut down the scheduler if running."""
    global _scheduler

    if _scheduler is None:
        logger.debug("No scheduler to stop")
        return

    if _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped")

    _scheduler = None
