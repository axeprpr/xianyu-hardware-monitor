"""Playwright-based scraper for Xianyu (Goofish) marketplace.

Launches a headless Chromium browser, loads login cookies, and
scrapes search results for hardware listings.
"""

from __future__ import annotations

import asyncio
import logging
import random
import re
from urllib.parse import quote

from playwright.async_api import async_playwright, Browser, BrowserContext, Page

from app.config import get_settings
from app.scrapers.base import BaseScraper, ScrapedItem
from app.scrapers.login import load_cookies, check_login_status

logger = logging.getLogger(__name__)

XIANYU_SEARCH_URL = "https://www.goofish.com/search?q={keyword}"
MOBILE_SEARCH_URL = "https://h5.m.goofish.com/search/item?q={keyword}"


class XianyuScraper(BaseScraper):
    """Playwright-based scraper for Xianyu (闲鱼 / Goofish)."""

    def __init__(self) -> None:
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None
        self._settings = get_settings()

    async def _ensure_browser(self) -> Page:
        """Launch browser and load cookies if not already running."""
        if self._page is not None and not self._page.is_closed():
            return self._page

        pw = await async_playwright().start()
        self._browser = await pw.chromium.launch(
            headless=True,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-dev-shm-usage",
            ],
        )
        self._context = await self._browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            viewport={"width": 1920, "height": 1080},
            locale="zh-CN",
        )

        # Stealth: remove webdriver flag
        await self._context.add_init_script(
            """
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            window.chrome = { runtime: {} };
            """
        )

        cookies_loaded = await load_cookies(self._context)
        if not cookies_loaded:
            logger.warning("No cookies loaded - scraping may fail due to login requirement")

        self._page = await self._context.new_page()

        # Verify login status
        logged_in = await check_login_status(self._page)
        if not logged_in:
            logger.warning(
                "Not logged in to Xianyu. Please provide valid cookies in data/cookies/"
            )

        return self._page

    async def search(
        self,
        keyword: str,
        page_limit: int = 5,
    ) -> list[ScrapedItem]:
        """Search Xianyu for listings matching the keyword.

        Args:
            keyword: Search term (e.g. "RTX 4090").
            page_limit: Maximum number of result pages to scrape.

        Returns:
            List of scraped listing items.
        """
        page = await self._ensure_browser()
        all_items: list[ScrapedItem] = []
        max_pages = min(page_limit, self._settings.SCRAPER_MAX_PAGES)

        logger.info("Searching Xianyu for '%s' (max %d pages)", keyword, max_pages)

        for page_num in range(1, max_pages + 1):
            try:
                items = await self._scrape_search_page(page, keyword, page_num)
                if not items:
                    logger.info(
                        "No more results for '%s' at page %d, stopping",
                        keyword,
                        page_num,
                    )
                    break

                all_items.extend(items)
                logger.info(
                    "Page %d for '%s': found %d items (total: %d)",
                    page_num,
                    keyword,
                    len(items),
                    len(all_items),
                )

                # Random delay between pages
                if page_num < max_pages:
                    delay = self._settings.SCRAPER_REQUEST_DELAY + random.uniform(0.5, 2.0)
                    logger.debug("Waiting %.1f seconds before next page", delay)
                    await asyncio.sleep(delay)

            except Exception:
                logger.exception(
                    "Error scraping page %d for keyword '%s'", page_num, keyword
                )
                break

        logger.info(
            "Finished scraping '%s': %d total items from %d pages",
            keyword,
            len(all_items),
            min(page_num, max_pages),
        )
        return all_items

    async def _scrape_search_page(
        self,
        page: Page,
        keyword: str,
        page_num: int,
    ) -> list[ScrapedItem]:
        """Scrape a single search results page."""
        encoded_kw = quote(keyword)
        url = XIANYU_SEARCH_URL.format(keyword=encoded_kw)
        if page_num > 1:
            url += f"&page={page_num}"

        await page.goto(url, wait_until="domcontentloaded", timeout=30000)

        # Wait for listings to load
        try:
            await page.wait_for_selector(
                '[class*="item"], [class*="card"], [class*="feed"]',
                timeout=10000,
            )
        except Exception:
            logger.debug("Timeout waiting for listing elements on page %d", page_num)
            # Try scrolling to trigger lazy loading
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight / 2)")
            await asyncio.sleep(1.5)
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await asyncio.sleep(1.5)

        items = await self._extract_items_from_page(page)
        return items

    async def _extract_items_from_page(self, page: Page) -> list[ScrapedItem]:
        """Extract listing data from the currently loaded page."""
        items: list[ScrapedItem] = []

        try:
            # Try to extract structured data from the page using JavaScript
            raw_items = await page.evaluate(
                """
                () => {
                    const results = [];

                    // Strategy 1: Look for item cards with data attributes
                    const cards = document.querySelectorAll(
                        '[class*="item-card"], [class*="feed-item"], ' +
                        '[class*="search-item"], [class*="ItemCard"], ' +
                        '[class*="goods-item"], a[href*="/item/"]'
                    );

                    for (const card of cards) {
                        try {
                            // Extract item ID from link
                            const link = card.querySelector('a[href*="/item/"]') || card;
                            const href = link.getAttribute('href') || '';
                            const idMatch = href.match(/item[/]([\\w]+)/);
                            const itemId = idMatch ? idMatch[1] : null;

                            if (!itemId) continue;

                            // Extract title
                            const titleEl = card.querySelector(
                                '[class*="title"], [class*="name"], h3, h4'
                            );
                            const title = titleEl
                                ? titleEl.innerText.trim()
                                : card.innerText.split('\\n')[0]?.trim();

                            if (!title || title.length < 2) continue;

                            // Extract price
                            const priceEl = card.querySelector(
                                '[class*="price"], [class*="Price"]'
                            );
                            let priceText = priceEl ? priceEl.innerText : '';
                            let price = 0;
                            const priceMatch = priceText.match(
                                /[\\d]+\\.?[\\d]*/
                            );
                            if (priceMatch) {
                                price = Math.round(parseFloat(priceMatch[0]) * 100);
                            }

                            // Extract images
                            const imgEls = card.querySelectorAll('img');
                            const images = [];
                            for (const img of imgEls) {
                                const src = img.getAttribute('src') ||
                                            img.getAttribute('data-src') || '';
                                if (src && !src.includes('avatar') &&
                                    !src.includes('icon')) {
                                    images.push(src);
                                }
                            }

                            // Extract seller info
                            const sellerEl = card.querySelector(
                                '[class*="seller"], [class*="user"], [class*="nick"]'
                            );
                            const seller = sellerEl
                                ? sellerEl.innerText.trim()
                                : null;

                            // Extract location
                            const locEl = card.querySelector(
                                '[class*="location"], [class*="area"], [class*="city"]'
                            );
                            const location = locEl
                                ? locEl.innerText.trim()
                                : null;

                            results.push({
                                xianyu_id: itemId,
                                title: title,
                                price: price,
                                seller_id: seller,
                                location: location,
                                images: images.slice(0, 5),
                            });
                        } catch (e) {
                            // Skip individual card errors
                        }
                    }

                    return results;
                }
                """
            )

            for raw in raw_items:
                xianyu_id = raw.get("xianyu_id", "")
                title = raw.get("title", "")
                price = raw.get("price", 0)

                if not xianyu_id or not title:
                    continue

                items.append(
                    ScrapedItem(
                        xianyu_id=str(xianyu_id),
                        title=title,
                        price=price,
                        seller_id=raw.get("seller_id"),
                        location=raw.get("location"),
                        images=raw.get("images", []),
                        raw_data=raw,
                    )
                )

        except Exception:
            logger.exception("Failed to extract items from page")

        # Deduplicate by xianyu_id
        seen_ids: set[str] = set()
        unique_items: list[ScrapedItem] = []
        for item in items:
            if item.xianyu_id not in seen_ids:
                seen_ids.add(item.xianyu_id)
                unique_items.append(item)

        return unique_items

    async def close(self) -> None:
        """Close the browser and release resources."""
        if self._page and not self._page.is_closed():
            await self._page.close()
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()

        self._page = None
        self._context = None
        self._browser = None
        logger.info("Xianyu scraper browser closed")
