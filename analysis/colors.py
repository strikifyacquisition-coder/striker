"""
Color extraction and categorisation from screenshots and CSS.
"""
import logging
import re
from pathlib import Path

from colorthief import ColorThief

logger = logging.getLogger(__name__)


def _rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def extract_colors_from_screenshot(path: str) -> dict:
    """
    Use ColorThief to extract the dominant color and a 6-color palette
    from a screenshot file.
    Returns {'dominant': '#RRGGBB', 'palette': ['#RRGGBB', ...]}.
    """
    if not path or not Path(path).exists():
        return {"dominant": None, "palette": []}
    try:
        ct = ColorThief(path)
        dominant = _rgb_to_hex(ct.get_color(quality=1))
        palette = [_rgb_to_hex(c) for c in ct.get_palette(color_count=6, quality=1)]
        return {"dominant": dominant, "palette": palette}
    except Exception as exc:
        logger.warning("Color extraction failed for %s: %s", path, exc)
        return {"dominant": None, "palette": []}


def categorize_color(hex_color: str) -> str:
    """
    Bucket a hex color into a human-readable category:
    green | blue | brown/earth | gray/neutral | white | black | yellow/orange | red | other
    """
    if not hex_color:
        return "unknown"
    try:
        r, g, b = _hex_to_rgb(hex_color)
    except Exception:
        return "unknown"

    brightness = (r * 299 + g * 587 + b * 114) / 1000

    if brightness > 240:
        return "white/light"
    if brightness < 30:
        return "black/dark"

    # Simple heuristic bucketing
    if g > r and g > b and g > 80:
        return "green"
    if b > r and b > g and b > 80:
        return "blue"
    if r > 180 and g > 100 and b < 80:
        return "yellow/orange"
    if r > 150 and g < 100 and b < 100:
        return "red/maroon"
    if r > 120 and g > 80 and b < 80 and r > g:
        return "brown/earth"
    if abs(r - g) < 20 and abs(g - b) < 20:
        return "gray/neutral"
    return "other"


def summarize_color_trends(all_site_data: list[dict]) -> dict:
    """
    Given a list of SiteData dicts, aggregate color info:
    - Top dominant colors (hex frequency)
    - Color category distribution
    """
    dominant_freq: dict[str, int] = {}
    category_freq: dict[str, int] = {}

    for site in all_site_data:
        dominant = site.get("dominant_color")
        palette = site.get("color_palette", [])

        if dominant:
            dominant_freq[dominant] = dominant_freq.get(dominant, 0) + 1
            cat = categorize_color(dominant)
            category_freq[cat] = category_freq.get(cat, 0) + 1

        for color in palette:
            cat = categorize_color(color)
            category_freq[cat] = category_freq.get(cat, 0) + 1

    top_dominants = sorted(dominant_freq.items(), key=lambda x: x[1], reverse=True)[:15]
    top_categories = sorted(category_freq.items(), key=lambda x: x[1], reverse=True)

    return {
        "top_dominant_colors": top_dominants,
        "category_distribution": top_categories,
    }
