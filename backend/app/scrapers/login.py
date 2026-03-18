"""Login state management for Xianyu browser sessions.

Handles saving, loading, and verifying browser cookies to maintain
login state across scraping sessions.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from playwright.async_api import BrowserContext, Page

logger = logging.getLogger(__name__)

DEFAULT_COOKIE_PATH = Path("data/cookies/xianyu_cookies.json")


def _ensure_cookie_dir(cookie_path: Path) -> None:
    """Ensure the parent directory for the cookie file exists."""
    cookie_path.parent.mkdir(parents=True, exist_ok=True)


async def save_cookies(
    page: Page,
    cookie_path: Path = DEFAULT_COOKIE_PATH,
) -> None:
    """Save the current browser cookies to a JSON file.

    Args:
        page: The Playwright page from which to extract cookies.
        cookie_path: Path to save the cookie JSON file.
    """
    _ensure_cookie_dir(cookie_path)

    context = page.context
    cookies = await context.cookies()

    cookie_path.write_text(json.dumps(cookies, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("Saved %d cookies to %s", len(cookies), cookie_path)


async def load_cookies(
    context: BrowserContext,
    cookie_path: Path = DEFAULT_COOKIE_PATH,
) -> bool:
    """Load cookies from a JSON file into the browser context.

    Args:
        context: The Playwright browser context to load cookies into.
        cookie_path: Path to the cookie JSON file.

    Returns:
        True if cookies were loaded successfully, False otherwise.
    """
    if not cookie_path.exists():
        logger.warning("Cookie file not found: %s", cookie_path)
        return False

    try:
        raw = cookie_path.read_text(encoding="utf-8")
        cookies = json.loads(raw)

        if not isinstance(cookies, list) or not cookies:
            logger.warning("Cookie file is empty or invalid: %s", cookie_path)
            return False

        await context.add_cookies(cookies)
        logger.info("Loaded %d cookies from %s", len(cookies), cookie_path)
        return True

    except json.JSONDecodeError:
        logger.error("Failed to parse cookie file: %s", cookie_path)
        return False
    except Exception:
        logger.exception("Error loading cookies from %s", cookie_path)
        return False


async def check_login_status(page: Page) -> bool:
    """Check whether the current page session is logged in to Xianyu.

    Navigates to the Xianyu homepage if not already there and checks
    for login indicators in the page content.

    Args:
        page: The Playwright page to check.

    Returns:
        True if the user appears to be logged in, False otherwise.
    """
    try:
        current_url = page.url
        if "xianyu" not in current_url and "goofish" not in current_url:
            await page.goto("https://www.goofish.com/", wait_until="domcontentloaded", timeout=15000)

        # Check for login indicators: look for user avatar or login button
        # If login button is visible, the user is NOT logged in
        login_btn = page.locator('a[href*="login"], [class*="login-btn"], [data-spm*="login"]')
        is_login_visible = await login_btn.first.is_visible(timeout=3000)

        if is_login_visible:
            logger.info("Login button detected - user is NOT logged in")
            return False

        # Check for user-specific elements that indicate logged-in state
        user_avatar = page.locator('[class*="avatar"], [class*="user-icon"], [class*="my-info"]')
        try:
            is_avatar_visible = await user_avatar.first.is_visible(timeout=3000)
            if is_avatar_visible:
                logger.info("User avatar detected - user is logged in")
                return True
        except Exception:
            pass

        # Fallback: check cookies for session tokens
        context = page.context
        cookies = await context.cookies(["https://www.goofish.com", "https://h5.m.goofish.com"])
        session_cookies = [c for c in cookies if c["name"] in ("_m_h5_tk", "cookie2", "sgcookie")]
        if len(session_cookies) >= 2:
            logger.info("Session cookies found - likely logged in")
            return True

        logger.info("Could not confirm login status - assuming not logged in")
        return False

    except Exception:
        logger.exception("Error checking login status")
        return False
