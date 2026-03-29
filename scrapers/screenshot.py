"""
Full-page screenshot capture using Playwright.
"""
import logging
from pathlib import Path

from playwright.sync_api import Page

from config import SCREENSHOTS_DIR, SCREENSHOT_WIDTH

logger = logging.getLogger(__name__)


def capture_screenshot(page: Page, url: str) -> str | None:
    """
    Capture a full-page screenshot of the current page.
    Returns the file path as a string, or None on failure.
    """
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

    # Build a safe filename from the URL
    safe_name = (
        url.replace("https://", "")
           .replace("http://", "")
           .replace("/", "_")
           .replace(".", "_")
           .strip("_")
    )
    safe_name = safe_name[:100]  # cap length
    dest = SCREENSHOTS_DIR / f"{safe_name}.png"

    try:
        # Scroll to bottom to trigger lazy-load, then back to top
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(800)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(300)

        page.screenshot(
            path=str(dest),
            full_page=True,
            timeout=20_000,
        )
        logger.info("Screenshot saved: %s", dest)
        return str(dest)
    except Exception as exc:
        logger.warning("Screenshot failed for %s: %s", url, exc)
        return None


def capture_viewport_screenshot(page: Page, url: str) -> str | None:
    """
    Capture only the visible viewport (above-the-fold) screenshot.
    Useful for thumbnail previews in the slide deck.
    """
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

    safe_name = (
        url.replace("https://", "")
           .replace("http://", "")
           .replace("/", "_")
           .replace(".", "_")
           .strip("_")
    )
    safe_name = safe_name[:100]
    dest = SCREENSHOTS_DIR / f"{safe_name}_vp.png"

    try:
        page.screenshot(path=str(dest), full_page=False, timeout=10_000)
        return str(dest)
    except Exception as exc:
        logger.warning("Viewport screenshot failed for %s: %s", url, exc)
        return None
