"""
Playwright browser management with rate limiting, retries, and polite delays.
"""
import time
import random
import logging
from contextlib import contextmanager

from playwright.sync_api import sync_playwright, Browser, Page, TimeoutError as PWTimeout

from config import PAGE_TIMEOUT_MS, VIEWPORT_WIDTH, VIEWPORT_HEIGHT, SCRAPE_DELAY_SECONDS

logger = logging.getLogger(__name__)

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
]


@contextmanager
def get_browser():
    """Launch a Playwright Chromium browser and yield it, closing on exit."""
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu",
            ],
        )
        try:
            yield browser
        finally:
            browser.close()


def new_page(browser: Browser) -> Page:
    """Create a new page with standard viewport and a random user-agent."""
    context = browser.new_context(
        viewport={"width": VIEWPORT_WIDTH, "height": VIEWPORT_HEIGHT},
        user_agent=random.choice(USER_AGENTS),
        ignore_https_errors=True,
    )
    page = context.new_page()
    page.set_default_timeout(PAGE_TIMEOUT_MS)
    return page


def navigate_with_retry(page: Page, url: str, retries: int = 2) -> bool:
    """
    Navigate to a URL, retrying on timeout/network errors.
    Returns True on success, False if all attempts fail.
    """
    for attempt in range(retries + 1):
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=PAGE_TIMEOUT_MS)
            # Give JS a moment to settle
            try:
                page.wait_for_load_state("networkidle", timeout=8_000)
            except PWTimeout:
                pass  # Proceed even if networkidle times out
            return True
        except PWTimeout:
            logger.warning("Timeout on %s (attempt %d/%d)", url, attempt + 1, retries + 1)
        except Exception as exc:
            logger.warning("Error on %s (attempt %d/%d): %s", url, attempt + 1, retries + 1, exc)
        if attempt < retries:
            time.sleep(2 ** attempt)
    return False


def polite_delay():
    """Sleep for the configured delay plus a small random jitter."""
    jitter = random.uniform(0.5, 1.5)
    time.sleep(SCRAPE_DELAY_SECONDS + jitter)
