"""Abstract base class for marketplace scrapers."""

from __future__ import annotations

import abc
from dataclasses import dataclass, field


@dataclass
class ScrapedItem:
    """A single scraped listing from a marketplace."""

    xianyu_id: str
    title: str
    price: int  # in fen (cents)
    seller_id: str | None = None
    location: str | None = None
    description: str | None = None
    images: list[str] = field(default_factory=list)
    raw_data: dict | None = None


class BaseScraper(abc.ABC):
    """Abstract base class for marketplace scrapers.

    Subclasses must implement the `search` method to return scraped items
    from a specific marketplace.
    """

    @abc.abstractmethod
    async def search(
        self,
        keyword: str,
        page_limit: int = 5,
    ) -> list[ScrapedItem]:
        """Search for listings matching the given keyword.

        Args:
            keyword: Search term to look for.
            page_limit: Maximum number of pages to scrape.

        Returns:
            List of scraped items.
        """
        ...

    @abc.abstractmethod
    async def close(self) -> None:
        """Release any resources held by the scraper (browsers, etc.)."""
        ...
