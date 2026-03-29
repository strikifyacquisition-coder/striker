"""
Aggregate per-site SiteData dicts into summary statistics for the report.
"""
from collections import Counter

from analysis.colors import summarize_color_trends
from analysis.features import summarize_feature_adoption
from analysis.tech_stack import summarize_tech_stack


def aggregate(all_site_data: list[dict]) -> dict:
    """
    Roll up a list of SiteData dicts into a single summary dict used by
    the report generator.
    """
    successful = [s for s in all_site_data if not s.get("error")]
    n = len(successful)
    total = len(all_site_data)

    # --- Colors ---
    color_trends = summarize_color_trends(successful)

    # --- Features ---
    feature_pct = summarize_feature_adoption(successful)

    # --- Tech stack ---
    tech_counts = summarize_tech_stack(successful)

    # --- Fonts ---
    all_fonts: list[str] = []
    for site in successful:
        all_fonts.extend(site.get("fonts", []))
    font_counter = Counter(all_fonts)
    top_fonts = font_counter.most_common(10)

    # --- Nav styles ---
    nav_counter = Counter(s.get("nav_style", "unknown") for s in successful)
    nav_styles = dict(nav_counter.most_common())

    # --- Mobile responsiveness ---
    n_responsive = sum(1 for s in successful if s.get("is_mobile_responsive"))
    responsive_pct = round(n_responsive / n * 100, 1) if n else 0

    # --- Hero video ---
    n_hero_video = sum(1 for s in successful if s.get("has_hero_video"))
    hero_video_pct = round(n_hero_video / n * 100, 1) if n else 0

    # --- CTA text ---
    all_cta: list[str] = []
    for site in successful:
        all_cta.extend(site.get("cta_text", []))
    cta_counter = Counter(t.lower().strip() for t in all_cta if t)
    top_cta = cta_counter.most_common(20)

    # --- Page sections (most common ordering) ---
    all_sections: list[str] = []
    for site in successful:
        all_sections.extend(site.get("page_sections", []))
    section_counter = Counter(all_sections)
    top_sections = section_counter.most_common(10)

    # --- Screenshots (up to 9 for mosaic slide) ---
    screenshots = [
        s["screenshot_path"]
        for s in successful
        if s.get("screenshot_path")
    ][:9]

    # --- Showcase: top 4 sites with most features ---
    def feature_score(site: dict) -> int:
        keys = ["has_booking_form", "has_live_chat", "has_gallery", "has_before_after",
                "has_testimonials", "has_google_reviews", "has_certifications"]
        return sum(1 for k in keys if site.get(k))

    showcase_sites = sorted(successful, key=feature_score, reverse=True)[:4]

    return {
        "total_attempted": total,
        "total_successful": n,
        "color_trends": color_trends,
        "feature_pct": feature_pct,
        "tech_counts": tech_counts,
        "top_fonts": top_fonts,
        "nav_styles": nav_styles,
        "responsive_pct": responsive_pct,
        "hero_video_pct": hero_video_pct,
        "top_cta": top_cta,
        "top_sections": top_sections,
        "screenshots": screenshots,
        "showcase_sites": showcase_sites,
    }
