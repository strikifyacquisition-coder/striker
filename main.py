"""
Striker — Landscaping Industry Web Design Intelligence Tool

Usage:
  python main.py                     # Full run: scrape all seed URLs, build report, email it
  python main.py --test 5            # Scrape only 5 sites (quick smoke test)
  python main.py --no-email          # Scrape + build report, but don't send email
  python main.py --send-test         # Re-send the most recent report without re-scraping
  python main.py --report-only       # Skip scraping, rebuild report from cached JSON data
"""
import argparse
import json
import logging
import sys
from datetime import date
from pathlib import Path

from config import (
    SEED_URLS_FILE, MAX_SITES, OUTPUT_DIR, REPORTS_DIR, SCREENSHOTS_DIR,
    RECIPIENT_EMAIL,
)
from scrapers.browser import get_browser, new_page, navigate_with_retry, polite_delay
from scrapers.screenshot import capture_screenshot
from scrapers.page_analyzer import (
    extract_fonts, extract_css_colors, detect_nav_style,
    detect_hero_video, extract_cta_text, extract_page_sections, is_mobile_responsive,
)
from analysis.colors import extract_colors_from_screenshot
from analysis.features import detect_all_features
from analysis.tech_stack import detect_tech_stack
from analysis.aggregator import aggregate
from report.slide_builder import build_presentation
from email_sender.gmail import send_report

# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Data persistence helpers
# ---------------------------------------------------------------------------
CACHE_FILE = OUTPUT_DIR / "scrape_cache.json"


def load_seed_urls() -> list[str]:
    with open(SEED_URLS_FILE) as f:
        data = json.load(f)
    return data.get("urls", [])


def save_cache(all_site_data: list[dict]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(CACHE_FILE, "w") as f:
        json.dump(all_site_data, f, indent=2)
    logger.info("Scraped data cached to %s", CACHE_FILE)


def load_cache() -> list[dict]:
    if not CACHE_FILE.exists():
        return []
    with open(CACHE_FILE) as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Core scraper
# ---------------------------------------------------------------------------

def scrape_site(browser, url: str) -> dict:
    """
    Scrape a single URL and return a SiteData dict.
    """
    site_data: dict = {"url": url, "scraped_at": date.today().isoformat(), "error": None}

    page = new_page(browser)
    try:
        success = navigate_with_retry(page, url)
        if not success:
            site_data["error"] = "navigation_failed"
            return site_data

        # Screenshot (must happen before color extraction)
        screenshot_path = capture_screenshot(page, url)
        site_data["screenshot_path"] = screenshot_path

        # Color extraction from screenshot
        color_data = extract_colors_from_screenshot(screenshot_path)
        site_data["dominant_color"] = color_data.get("dominant")
        site_data["color_palette"] = color_data.get("palette", [])

        # CSS / design analysis
        site_data["fonts"] = extract_fonts(page)
        site_data["nav_style"] = detect_nav_style(page)
        site_data["has_hero_video"] = detect_hero_video(page)
        site_data["cta_text"] = extract_cta_text(page)
        site_data["page_sections"] = extract_page_sections(page)
        site_data["is_mobile_responsive"] = is_mobile_responsive(page)

        # Feature detection
        features = detect_all_features(page)
        site_data.update(features)

        # Tech stack
        site_data["tech_stack"] = detect_tech_stack(page)

        logger.info("  ✓ %s  [%s]  dominant=%s",
                    url, site_data["tech_stack"], site_data["dominant_color"])

    except Exception as exc:
        logger.warning("  ✗ %s  error: %s", url, exc)
        site_data["error"] = str(exc)
    finally:
        try:
            page.context.close()
        except Exception:
            pass

    return site_data


# ---------------------------------------------------------------------------
# Pipeline stages
# ---------------------------------------------------------------------------

def run_scraping(urls: list[str]) -> list[dict]:
    """Run the full scraping pipeline and return all SiteData dicts."""
    all_site_data: list[dict] = []
    total = len(urls)

    logger.info("Starting scrape of %d URLs...", total)
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

    with get_browser() as browser:
        for i, url in enumerate(urls, start=1):
            logger.info("[%d/%d] Scraping %s", i, total, url)
            site_data = scrape_site(browser, url)
            all_site_data.append(site_data)
            polite_delay()

    successful = sum(1 for s in all_site_data if not s.get("error"))
    logger.info("Scraping complete. %d/%d succeeded.", successful, total)
    return all_site_data


def run_report(all_site_data: list[dict]) -> str:
    """Aggregate data and build the .pptx report. Returns the output path."""
    logger.info("Aggregating data...")
    summary = aggregate(all_site_data)

    today_str = date.today().strftime("%Y-%m-%d")
    report_filename = f"landscaping_design_report_{today_str}.pptx"
    report_path = str(REPORTS_DIR / report_filename)

    logger.info("Building 18-slide presentation...")
    build_presentation(summary, report_path)
    logger.info("Report saved: %s", report_path)
    return report_path


def run_email(report_path: str) -> bool:
    """Email the report and return True on success."""
    if not RECIPIENT_EMAIL:
        logger.error("RECIPIENT_EMAIL not set in .env — skipping email.")
        return False
    logger.info("Sending report to %s...", RECIPIENT_EMAIL)
    return send_report(report_path)


def find_latest_report() -> str | None:
    """Find the most recently created .pptx in the reports directory."""
    if not REPORTS_DIR.exists():
        return None
    reports = sorted(REPORTS_DIR.glob("*.pptx"), key=lambda p: p.stat().st_mtime, reverse=True)
    return str(reports[0]) if reports else None


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def parse_args():
    parser = argparse.ArgumentParser(
        description="Striker — Landscaping Web Design Intelligence Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--test", type=int, metavar="N",
                        help="Scrape only the first N URLs (smoke test mode)")
    parser.add_argument("--no-email", action="store_true",
                        help="Build report but don't send email")
    parser.add_argument("--send-test", action="store_true",
                        help="Re-send the most recent existing report without re-scraping")
    parser.add_argument("--report-only", action="store_true",
                        help="Skip scraping; rebuild report from cached scrape_cache.json")
    return parser.parse_args()


def main():
    args = parse_args()

    # --send-test: just email the latest report
    if args.send_test:
        report_path = find_latest_report()
        if not report_path:
            logger.error("No existing report found in %s. Run a full scrape first.", REPORTS_DIR)
            sys.exit(1)
        logger.info("Sending existing report: %s", report_path)
        ok = run_email(report_path)
        sys.exit(0 if ok else 1)

    # --report-only: load cached data, skip scraping
    if args.report_only:
        all_site_data = load_cache()
        if not all_site_data:
            logger.error("No cached data at %s. Run a full scrape first.", CACHE_FILE)
            sys.exit(1)
        logger.info("Loaded %d cached site records.", len(all_site_data))
    else:
        # Normal scraping run
        urls = load_seed_urls()
        if args.test:
            urls = urls[:args.test]
            logger.info("TEST MODE: scraping first %d URLs only.", args.test)
        else:
            urls = urls[:MAX_SITES]

        all_site_data = run_scraping(urls)
        save_cache(all_site_data)

    # Build report
    report_path = run_report(all_site_data)
    print(f"\n{'='*60}")
    print(f"  Report generated: {report_path}")
    print(f"{'='*60}\n")

    # Email report
    if not args.no_email:
        ok = run_email(report_path)
        if ok:
            print(f"  Report emailed to: {RECIPIENT_EMAIL}")
        else:
            print("  Email failed — check .env credentials and logs above.")
            sys.exit(1)
    else:
        print("  Email skipped (--no-email flag).")


if __name__ == "__main__":
    main()
