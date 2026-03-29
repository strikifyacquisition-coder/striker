"""
CMS / platform fingerprinting for landscaping websites.
Detects: WordPress, Wix, Squarespace, Webflow, Shopify, and Custom.
"""
import logging
from playwright.sync_api import Page

logger = logging.getLogger(__name__)

FINGERPRINTS: dict[str, list[str]] = {
    "WordPress": [
        "/wp-content/", "/wp-includes/", "wp-json", "wordpress",
        'generator" content="WordPress', 'name="generator" content="WordPress',
    ],
    "Wix": [
        "wix.com", "static.wixstatic.com", "wixsite.com", "_wix_",
        'data-mesh-id', "wix-code",
    ],
    "Squarespace": [
        "squarespace.com", "squarespace-cdn.com", "static1.squarespace.com",
        "squarespace", "Squarespace",
    ],
    "Webflow": [
        "webflow.com", "webflow.io", "data-wf-page", "data-wf-site",
    ],
    "Shopify": [
        "cdn.shopify.com", "myshopify.com", "Shopify.theme",
    ],
    "GoDaddy": [
        "godaddy.com", "godaddysites.com", "secureserver.net/website-builder",
    ],
    "Duda": [
        "dudaone.com", "multiscreensite.com", "duda.co",
    ],
}


def detect_tech_stack(page: Page) -> str:
    """
    Return the detected CMS/platform name, or 'Custom' if none matches.
    """
    try:
        html = page.content()
    except Exception:
        return "Unknown"

    html_lower = html.lower()

    for platform, signals in FINGERPRINTS.items():
        if any(signal.lower() in html_lower for signal in signals):
            return platform

    return "Custom"


def summarize_tech_stack(all_site_data: list[dict]) -> dict[str, int]:
    """
    Return a frequency count of tech stacks across all scraped sites.
    e.g. {'WordPress': 45, 'Wix': 22, 'Custom': 18, ...}
    """
    counts: dict[str, int] = {}
    for site in all_site_data:
        stack = site.get("tech_stack", "Unknown")
        counts[stack] = counts.get(stack, 0) + 1
    return dict(sorted(counts.items(), key=lambda x: x[1], reverse=True))
