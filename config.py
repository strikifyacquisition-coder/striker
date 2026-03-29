import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "./output"))
SCREENSHOTS_DIR = OUTPUT_DIR / "screenshots"
REPORTS_DIR = OUTPUT_DIR / "reports"
SEED_URLS_FILE = BASE_DIR / "data" / "seed_urls.json"

GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS", "")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")
RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL", "")

MAX_SITES = int(os.getenv("MAX_SITES", "150"))
SCRAPE_DELAY_SECONDS = float(os.getenv("SCRAPE_DELAY_SECONDS", "2"))

# Playwright settings
PAGE_TIMEOUT_MS = 30_000
VIEWPORT_WIDTH = 1440
VIEWPORT_HEIGHT = 900
SCREENSHOT_WIDTH = 1440

# Report settings
REPORT_TITLE = "Landscaping Industry Web Design Report"
SLIDE_WIDTH_INCHES = 13.33
SLIDE_HEIGHT_INCHES = 7.5
