"""
Extract design data from a loaded Playwright page:
- CSS computed styles (colors, fonts)
- Navigation style detection
- Hero section detection
- CTA button text
- Page section ordering
"""
import re
import logging
from playwright.sync_api import Page

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# CSS / style extraction
# ---------------------------------------------------------------------------

def extract_fonts(page: Page) -> list[str]:
    """Return unique font-family names used across key elements."""
    try:
        fonts = page.evaluate("""
            () => {
                const selectors = ['body', 'h1', 'h2', 'p', 'nav', '.hero, [class*="hero"]',
                                   'button, .btn, [class*="btn"]'];
                const found = new Set();
                selectors.forEach(sel => {
                    try {
                        const el = document.querySelector(sel);
                        if (el) {
                            const ff = getComputedStyle(el).fontFamily;
                            ff.split(',').forEach(f => {
                                const clean = f.trim().replace(/['"]/g, '');
                                if (clean && clean !== 'inherit') found.add(clean);
                            });
                        }
                    } catch(e) {}
                });
                return [...found];
            }
        """)
        return [f for f in (fonts or []) if f]
    except Exception as exc:
        logger.debug("Font extraction failed: %s", exc)
        return []


def extract_css_colors(page: Page) -> list[str]:
    """Extract hex and rgb colors referenced in all <style> tags and inline styles."""
    try:
        html = page.content()
    except Exception:
        return []

    hex_re = re.compile(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b')
    rgb_re = re.compile(r'rgba?\s*\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)')

    colors = []
    for match in hex_re.finditer(html):
        h = match.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        colors.append(f"#{h.upper()}")

    for match in rgb_re.finditer(html):
        r, g, b = int(match.group(1)), int(match.group(2)), int(match.group(3))
        colors.append(f"#{r:02X}{g:02X}{b:02X}")

    # Deduplicate while preserving order
    seen = set()
    unique = []
    for c in colors:
        if c not in seen:
            seen.add(c)
            unique.append(c)
    return unique


# ---------------------------------------------------------------------------
# Navigation style
# ---------------------------------------------------------------------------

def detect_nav_style(page: Page) -> str:
    """Return 'sticky' | 'hamburger' | 'mega' | 'static'."""
    try:
        result = page.evaluate("""
            () => {
                const nav = document.querySelector('nav, header, [class*="navbar"], [class*="nav-"]');
                if (!nav) return 'unknown';
                const style = getComputedStyle(nav);
                const position = style.position;

                // Hamburger / mobile toggle check
                const hamburger = document.querySelector(
                    '[class*="hamburger"], [class*="menu-toggle"], [class*="nav-toggle"], ' +
                    'button[aria-label*="menu" i], button[aria-label*="nav" i]'
                );
                if (hamburger && getComputedStyle(hamburger).display !== 'none') {
                    return 'hamburger';
                }

                // Mega menu check
                const megaMenu = document.querySelector(
                    '[class*="mega"], [class*="dropdown-mega"], ul.mega-menu'
                );
                if (megaMenu) return 'mega';

                if (position === 'sticky' || position === 'fixed') return 'sticky';
                return 'static';
            }
        """)
        return result or "unknown"
    except Exception as exc:
        logger.debug("Nav detection failed: %s", exc)
        return "unknown"


# ---------------------------------------------------------------------------
# Hero section
# ---------------------------------------------------------------------------

def detect_hero_video(page: Page) -> bool:
    """Return True if the page has a video in the hero/banner area."""
    try:
        return page.evaluate("""
            () => {
                const videos = document.querySelectorAll('video');
                return videos.length > 0;
            }
        """) or False
    except Exception:
        return False


# ---------------------------------------------------------------------------
# CTA buttons
# ---------------------------------------------------------------------------

def extract_cta_text(page: Page) -> list[str]:
    """Return text from buttons and prominent call-to-action links (deduplicated)."""
    try:
        texts = page.evaluate("""
            () => {
                const selectors = [
                    'button',
                    'a.btn', 'a[class*="btn"]', 'a[class*="button"]',
                    '[class*="cta"]',
                    'a[href*="contact"]', 'a[href*="quote"]', 'a[href*="book"]',
                ];
                const found = new Set();
                selectors.forEach(sel => {
                    document.querySelectorAll(sel).forEach(el => {
                        const t = el.innerText.trim();
                        if (t && t.length < 60) found.add(t);
                    });
                });
                return [...found].slice(0, 15);
            }
        """)
        return [t for t in (texts or []) if t]
    except Exception as exc:
        logger.debug("CTA extraction failed: %s", exc)
        return []


# ---------------------------------------------------------------------------
# Page section ordering
# ---------------------------------------------------------------------------

def extract_page_sections(page: Page) -> list[str]:
    """
    Return a simplified ordered list of detected top-level page sections,
    e.g. ['hero', 'services', 'gallery', 'testimonials', 'contact', 'footer'].
    """
    SECTION_KEYWORDS = {
        "hero":         ["hero", "banner", "jumbotron", "intro", "splash"],
        "services":     ["service", "offering", "what-we-do", "what_we_do"],
        "gallery":      ["gallery", "portfolio", "projects", "work", "before-after"],
        "testimonials": ["testimonial", "review", "client", "feedback"],
        "about":        ["about", "our-story", "who-we-are"],
        "contact":      ["contact", "get-in-touch", "reach-us", "quote", "estimate"],
        "blog":         ["blog", "news", "articles", "insights"],
        "footer":       ["footer"],
    }

    try:
        class_list: list[str] = page.evaluate("""
            () => {
                const sections = [];
                document.querySelectorAll('section, div[class], article').forEach(el => {
                    const cls = (el.className || '').toLowerCase();
                    const id  = (el.id || '').toLowerCase();
                    sections.push(cls + ' ' + id);
                });
                return sections.slice(0, 80);
            }
        """) or []
    except Exception:
        return []

    found_sections: list[str] = []
    seen: set[str] = set()
    for cls_id in class_list:
        for section_name, keywords in SECTION_KEYWORDS.items():
            if section_name not in seen and any(kw in cls_id for kw in keywords):
                found_sections.append(section_name)
                seen.add(section_name)

    return found_sections


# ---------------------------------------------------------------------------
# Mobile viewport meta tag
# ---------------------------------------------------------------------------

def is_mobile_responsive(page: Page) -> bool:
    """Return True if the page has a responsive viewport meta tag."""
    try:
        return page.evaluate("""
            () => {
                const meta = document.querySelector('meta[name="viewport"]');
                if (!meta) return false;
                return meta.content.includes('width=device-width');
            }
        """) or False
    except Exception:
        return False
