"""
Boolean feature detection for landscaping websites.
Detects: booking forms, live chat, galleries, before/after sliders,
testimonials, Google reviews badges, certifications.
"""
import logging
from playwright.sync_api import Page

logger = logging.getLogger(__name__)


def _page_has(page: Page, selectors: list[str], text_matches: list[str] | None = None) -> bool:
    """Return True if any selector matches OR any text_match appears in page HTML."""
    try:
        html_lower = page.content().lower()
    except Exception:
        return False

    # Check text matches in raw HTML
    if text_matches:
        for term in text_matches:
            if term.lower() in html_lower:
                return True

    # Check CSS selectors
    for selector in selectors:
        try:
            count = page.locator(selector).count()
            if count > 0:
                return True
        except Exception:
            continue
    return False


def has_booking_form(page: Page) -> bool:
    return _page_has(
        page,
        selectors=[
            "form[class*='book']", "form[class*='schedule']", "form[class*='appoint']",
            "form[id*='book']", "form[id*='schedule']",
            "a[href*='book']", "a[href*='schedule']", "a[href*='appointment']",
        ],
        text_matches=["book now", "schedule a", "request a quote", "get a quote", "free estimate",
                      "book online", "schedule online", "request service"],
    )


def has_live_chat(page: Page) -> bool:
    return _page_has(
        page,
        selectors=[
            "[class*='livechat']", "[class*='live-chat']", "[id*='livechat']",
            "[class*='intercom']", "[id*='intercom']",
            "[class*='drift']", "[id*='drift']",
            "[class*='hubspot-messages']",
            "iframe[src*='chat']",
        ],
        text_matches=["livechat", "live chat", "chat with us", "chat now",
                      "intercom", "drift.com", "tidio", "tawk.to", "crisp.chat"],
    )


def has_gallery(page: Page) -> bool:
    return _page_has(
        page,
        selectors=[
            "[class*='gallery']", "[class*='portfolio']", "[class*='lightbox']",
            "[id*='gallery']", "[id*='portfolio']",
            ".wp-block-gallery", "figure.gallery",
        ],
        text_matches=["our work", "project gallery", "portfolio", "before & after",
                      "photo gallery", "view our projects"],
    )


def has_before_after_slider(page: Page) -> bool:
    return _page_has(
        page,
        selectors=[
            "[class*='before-after']", "[class*='before_after']",
            "[class*='twentytwenty']", "[class*='juxtapose']",
            "[class*='comparison-slider']",
        ],
        text_matches=["before & after", "before and after", "twentytwenty", "juxtapose"],
    )


def has_testimonials(page: Page) -> bool:
    return _page_has(
        page,
        selectors=[
            "[class*='testimonial']", "[class*='review']", "[id*='testimonial']",
            "blockquote", "[class*='quote']",
        ],
        text_matches=["testimonial", "what our clients say", "what customers say",
                      "customer reviews", "hear from our"],
    )


def has_google_reviews(page: Page) -> bool:
    return _page_has(
        page,
        selectors=[
            "iframe[src*='google.com/maps']",
            "[class*='google-review']", "[class*='google_review']",
            "[class*='birdeye']", "[class*='podium']",
        ],
        text_matches=["google reviews", "rated on google", "google rating",
                      "birdeye", "podium.com", "grade.us"],
    )


def has_certifications(page: Page) -> bool:
    return _page_has(
        page,
        selectors=[
            "[class*='certif']", "[class*='accredit']", "[class*='award']",
            "[class*='badge']", "[alt*='certified' i]", "[alt*='accredited' i]",
        ],
        text_matches=["certified", "licensed", "insured", "bbb accredited", "angi certified",
                      "planet member", "icpi certified", "nalp member", "award winning"],
    )


def detect_all_features(page: Page) -> dict[str, bool]:
    """Run all feature detectors and return a combined dict."""
    return {
        "has_booking_form":       has_booking_form(page),
        "has_live_chat":          has_live_chat(page),
        "has_gallery":            has_gallery(page),
        "has_before_after":       has_before_after_slider(page),
        "has_testimonials":       has_testimonials(page),
        "has_google_reviews":     has_google_reviews(page),
        "has_certifications":     has_certifications(page),
    }


def summarize_feature_adoption(all_site_data: list[dict]) -> dict[str, float]:
    """
    Given a list of SiteData dicts, return the percentage (0-100) of sites
    that have each feature.
    """
    feature_keys = [
        "has_booking_form", "has_live_chat", "has_gallery", "has_before_after",
        "has_testimonials", "has_google_reviews", "has_certifications",
    ]
    n = len(all_site_data)
    if n == 0:
        return {k: 0.0 for k in feature_keys}

    return {
        k: round(sum(1 for s in all_site_data if s.get(k)) / n * 100, 1)
        for k in feature_keys
    }
