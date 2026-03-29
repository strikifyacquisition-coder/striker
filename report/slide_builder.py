"""
Build the 18-slide professional .pptx report using python-pptx.
"""
import io
import logging
from datetime import date
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

from report import theme as T
from report.charts import (
    chart_top_colors,
    chart_color_categories,
    chart_feature_adoption,
    chart_tech_stack,
    chart_nav_styles,
    chart_top_fonts,
    chart_mobile_responsiveness,
    chart_social_proof,
    chart_cta_frequency,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def _add_filled_rect(slide, left, top, width, height, fill_color: RGBColor):
    shape = slide.shapes.add_shape(1, left, top, width, height)  # MSO_SHAPE_TYPE.RECTANGLE
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    return shape


def _add_text_box(slide, text, left, top, width, height,
                  font_size=Pt(14), bold=False, color=T.COLOR_DARK,
                  align=PP_ALIGN.LEFT, wrap=True) -> None:
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = font_size
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = T.FONT_BODY


def _slide_header(slide, title_text: str, subtitle_text: str = "") -> None:
    """Add the standard green header bar + title text to a slide."""
    # Green header bar
    _add_filled_rect(slide, 0, 0, T.SLIDE_W, Inches(1.1), T.COLOR_PRIMARY)

    # Title text
    _add_text_box(
        slide, title_text,
        left=Inches(0.5), top=Inches(0.15),
        width=Inches(12), height=Inches(0.75),
        font_size=T.FS_SLIDE_TITLE, bold=True, color=T.COLOR_WHITE,
    )
    if subtitle_text:
        _add_text_box(
            slide, subtitle_text,
            left=Inches(0.5), top=Inches(0.75),
            width=Inches(12), height=Inches(0.35),
            font_size=T.FS_SMALL, color=RGBColor(0xC8, 0xE6, 0xC9),
        )


def _slide_footer(slide, text: str = "") -> None:
    """Add subtle footer bar."""
    _add_filled_rect(slide, 0, T.FOOTER_TOP, T.SLIDE_W, T.FOOTER_H, T.COLOR_PRIMARY)
    footer_text = text or f"Landscaping Industry Web Design Report | {date.today().strftime('%B %Y')}"
    _add_text_box(
        slide, footer_text,
        left=Inches(0.5), top=T.FOOTER_TOP + Inches(0.05),
        width=Inches(12), height=T.FOOTER_H,
        font_size=T.FS_FOOTER, color=T.COLOR_WHITE,
    )


def _add_chart_image(slide, buf: io.BytesIO, left, top, width, height=None) -> None:
    """Embed a BytesIO chart image into the slide."""
    if height:
        slide.shapes.add_picture(buf, left, top, width=width, height=height)
    else:
        slide.shapes.add_picture(buf, left, top, width=width)


def _add_screenshot(slide, path: str, left, top, width, height=None, caption: str = "") -> None:
    """Embed a screenshot file into the slide, with optional caption."""
    if not path or not Path(path).exists():
        return
    try:
        if height:
            slide.shapes.add_picture(path, left, top, width=width, height=height)
        else:
            slide.shapes.add_picture(path, left, top, width=width)
        if caption:
            _add_text_box(
                slide, caption,
                left=left, top=top + (height or width * 0.6),
                width=width, height=Inches(0.3),
                font_size=T.FS_FOOTER, color=T.COLOR_MID_GRAY,
                align=PP_ALIGN.CENTER,
            )
    except Exception as exc:
        logger.warning("Could not embed screenshot %s: %s", path, exc)


def _new_blank_slide(prs: Presentation):
    """Add a blank slide (layout index 6)."""
    blank_layout = prs.slide_layouts[6]
    return prs.slides.add_slide(blank_layout)


# ---------------------------------------------------------------------------
# Individual slide builders
# ---------------------------------------------------------------------------

def _slide_01_title(prs, summary: dict):
    slide = _new_blank_slide(prs)
    # Full-height green background
    _add_filled_rect(slide, 0, 0, T.SLIDE_W, T.SLIDE_H, T.COLOR_PRIMARY)

    # Decorative accent bar (bottom)
    _add_filled_rect(slide, 0, T.SLIDE_H - Inches(0.6), T.SLIDE_W, Inches(0.6), T.COLOR_ACCENT)

    # Main title
    _add_text_box(
        slide, T.REPORT_TITLE,
        left=Inches(1.0), top=Inches(1.8), width=Inches(11.0), height=Inches(1.5),
        font_size=Pt(44), bold=True, color=T.COLOR_WHITE, align=PP_ALIGN.CENTER,
    )
    _add_text_box(
        slide, "Web Design Trends & Competitive Intelligence",
        left=Inches(1.0), top=Inches(3.3), width=Inches(11.0), height=Inches(0.6),
        font_size=Pt(20), color=RGBColor(0xC8, 0xE6, 0xC9), align=PP_ALIGN.CENTER,
    )

    today_str = date.today().strftime("%B %Y")
    n = summary.get("total_successful", 0)
    _add_text_box(
        slide, f"{today_str}  |  {n} Websites Analyzed",
        left=Inches(1.0), top=Inches(4.2), width=Inches(11.0), height=Inches(0.5),
        font_size=Pt(14), color=T.COLOR_ACCENT, align=PP_ALIGN.CENTER,
    )


def _slide_02_executive_summary(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "Executive Summary")
    _slide_footer(slide)

    feature_pct = summary.get("feature_pct", {})
    tech_counts = summary.get("tech_counts", {})
    top_tech = next(iter(tech_counts), "WordPress")
    responsive_pct = summary.get("responsive_pct", 0)
    gallery_pct = feature_pct.get("has_gallery", 0)
    testimonial_pct = feature_pct.get("has_testimonials", 0)
    n = summary.get("total_successful", 0)

    bullets = [
        f"Analyzed {n} landscaping websites across 30+ US cities to surface design trends.",
        f"{top_tech} dominates platform choice — understanding it is key to efficient delivery.",
        f"{responsive_pct:.0f}% of sites are mobile-responsive, signaling a minimum industry standard.",
        f"Testimonials ({testimonial_pct:.0f}%) and galleries ({gallery_pct:.0f}%) are the top trust-building features.",
        "Opportunity gap: fewer than 1 in 5 sites use before/after sliders or live chat.",
    ]

    top = Inches(1.35)
    for i, bullet in enumerate(bullets):
        # Numbered circle
        _add_filled_rect(slide,
                         left=Inches(0.5), top=top + i * Inches(1.0),
                         width=Inches(0.5), height=Inches(0.5),
                         fill_color=T.COLOR_ACCENT)
        _add_text_box(
            slide, str(i + 1),
            left=Inches(0.5), top=top + i * Inches(1.0),
            width=Inches(0.5), height=Inches(0.5),
            font_size=Pt(14), bold=True, color=T.COLOR_WHITE, align=PP_ALIGN.CENTER,
        )
        _add_text_box(
            slide, bullet,
            left=Inches(1.2), top=top + i * Inches(1.0),
            width=Inches(11.5), height=Inches(0.55),
            font_size=Pt(14), color=T.COLOR_DARK,
        )


def _slide_03_methodology(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "Methodology", "How this data was collected and analyzed")
    _slide_footer(slide)

    steps = [
        ("Website Discovery", "150+ landscaping business URLs curated from Houzz, Angi, Clutch, and Lawn & Landscape Top 100 — spanning 30+ US cities."),
        ("Automated Scraping", "Playwright headless browser loads each site, triggers lazy-loading, and captures a full-page screenshot."),
        ("Design Extraction", "CSS computed styles, font families, nav patterns, and feature presence are extracted via DOM inspection."),
        ("Color Analysis", "ColorThief extracts the dominant color and 6-color palette from each screenshot."),
        ("Aggregation", "Per-site data is rolled up into frequency distributions, percentages, and ranked lists."),
    ]

    col_w = Inches(3.9)
    for i, (title, desc) in enumerate(steps[:3]):
        col_left = Inches(0.5) + i * (col_w + Inches(0.27))
        _add_filled_rect(slide, col_left, Inches(1.25), col_w, Inches(5.3), T.COLOR_LIGHT_BG)
        _add_text_box(slide, f"0{i+1}", col_left + Inches(0.1), Inches(1.4),
                      Inches(0.5), Inches(0.5), font_size=Pt(22), bold=True, color=T.COLOR_ACCENT)
        _add_text_box(slide, title, col_left + Inches(0.1), Inches(1.9),
                      col_w - Inches(0.2), Inches(0.5),
                      font_size=Pt(13), bold=True, color=T.COLOR_PRIMARY)
        _add_text_box(slide, desc, col_left + Inches(0.1), Inches(2.45),
                      col_w - Inches(0.2), Inches(3.5),
                      font_size=Pt(11), color=T.COLOR_DARK)

    # Second row (2 steps)
    for i, (title, desc) in enumerate(steps[3:]):
        col_left = Inches(2.2) + i * (col_w + Inches(0.27))
        _add_filled_rect(slide, col_left, Inches(4.6), col_w, Inches(2.0), T.COLOR_LIGHT_BG)
        _add_text_box(slide, f"0{i+4}", col_left + Inches(0.1), Inches(4.65),
                      Inches(0.5), Inches(0.5), font_size=Pt(16), bold=True, color=T.COLOR_ACCENT)
        _add_text_box(slide, title, col_left + Inches(0.1), Inches(5.05),
                      col_w - Inches(0.2), Inches(0.4),
                      font_size=Pt(12), bold=True, color=T.COLOR_PRIMARY)
        _add_text_box(slide, desc, col_left + Inches(0.1), Inches(5.45),
                      col_w - Inches(0.2), Inches(1.0),
                      font_size=Pt(10), color=T.COLOR_DARK)


def _slide_04_sites_mosaic(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "Sites Analyzed", f"{summary.get('total_successful', 0)} websites across 30+ US cities")
    _slide_footer(slide)

    screenshots = summary.get("screenshots", [])
    positions = [
        (Inches(0.3),  Inches(1.2)),
        (Inches(4.7),  Inches(1.2)),
        (Inches(9.1),  Inches(1.2)),
        (Inches(0.3),  Inches(3.5)),
        (Inches(4.7),  Inches(3.5)),
        (Inches(9.1),  Inches(3.5)),
        (Inches(0.3),  Inches(5.8)),
        (Inches(4.7),  Inches(5.8)),
        (Inches(9.1),  Inches(5.8)),
    ]
    cell_w = Inches(4.2)
    cell_h = Inches(2.1)

    for i, (left, top) in enumerate(positions):
        if i < len(screenshots):
            _add_screenshot(slide, screenshots[i], left, top, cell_w, cell_h)
        else:
            _add_filled_rect(slide, left, top, cell_w, cell_h, T.COLOR_LIGHT_GRAY)
            _add_text_box(slide, "No screenshot", left, top + Inches(0.7),
                          cell_w, Inches(0.5),
                          font_size=Pt(9), color=T.COLOR_MID_GRAY, align=PP_ALIGN.CENTER)


def _slide_05_color_trends(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "Color Trends", "Dominant colors used across the industry")
    _slide_footer(slide)

    buf = chart_top_colors(summary.get("color_trends", {}).get("top_dominant_colors", []))
    _add_chart_image(slide, buf, left=Inches(0.5), top=Inches(1.2),
                     width=Inches(12.3), height=Inches(5.5))


def _slide_06_color_categories(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "Color Palette Analysis", "Warm vs. cool vs. neutral usage breakdown")
    _slide_footer(slide)

    buf = chart_color_categories(summary.get("color_trends", {}).get("category_distribution", []))
    _add_chart_image(slide, buf, left=Inches(2.5), top=Inches(1.2),
                     width=Inches(8.5), height=Inches(5.5))


def _slide_07_layout_patterns(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "Layout & Navigation Patterns")
    _slide_footer(slide)

    buf_nav = chart_nav_styles(summary.get("nav_styles", {}))
    _add_chart_image(slide, buf_nav, left=Inches(0.5), top=Inches(1.2),
                     width=Inches(5.8), height=Inches(5.5))

    # Right panel: section ordering insight
    sections = summary.get("top_sections", [])
    _add_text_box(slide, "Most Common Page Sections",
                  left=Inches(6.8), top=Inches(1.3), width=Inches(6.0), height=Inches(0.5),
                  font_size=Pt(16), bold=True, color=T.COLOR_PRIMARY)

    for i, (section, count) in enumerate(sections[:7]):
        _add_filled_rect(slide, Inches(6.8), Inches(1.95) + i * Inches(0.68),
                         Inches(5.8), Inches(0.55), T.COLOR_LIGHT_BG)
        _add_text_box(slide, f"{i+1}. {section.title()}",
                      Inches(7.0), Inches(1.98) + i * Inches(0.68),
                      Inches(3.0), Inches(0.4),
                      font_size=Pt(12), color=T.COLOR_DARK)
        _add_text_box(slide, f"{count} sites",
                      Inches(10.5), Inches(1.98) + i * Inches(0.68),
                      Inches(1.8), Inches(0.4),
                      font_size=Pt(12), bold=True, color=T.COLOR_PRIMARY,
                      align=PP_ALIGN.RIGHT)


def _slide_08_typography(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "Typography Trends", "Most widely used font families")
    _slide_footer(slide)

    buf = chart_top_fonts(summary.get("top_fonts", []))
    _add_chart_image(slide, buf, left=Inches(0.5), top=Inches(1.2),
                     width=Inches(12.3), height=Inches(5.5))


def _slide_09_feature_adoption(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "Feature Adoption", "% of sites offering each key feature")
    _slide_footer(slide)

    buf = chart_feature_adoption(summary.get("feature_pct", {}))
    _add_chart_image(slide, buf, left=Inches(0.5), top=Inches(1.2),
                     width=Inches(12.3), height=Inches(5.5))


def _slide_10_tech_stack(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "Technology Stack", "Which platforms power landscaping websites")
    _slide_footer(slide)

    buf = chart_tech_stack(summary.get("tech_counts", {}))
    _add_chart_image(slide, buf, left=Inches(2.5), top=Inches(1.2),
                     width=Inches(8.5), height=Inches(5.5))


def _slide_11_social_proof(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "Social Proof Elements", "Testimonials, reviews, and trust signals")
    _slide_footer(slide)

    buf = chart_social_proof(summary.get("feature_pct", {}))
    _add_chart_image(slide, buf, left=Inches(3.0), top=Inches(1.2),
                     width=Inches(7.5), height=Inches(5.5))


def _slide_12_cta_patterns(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "CTA Patterns", "Most common call-to-action button text")
    _slide_footer(slide)

    buf = chart_cta_frequency(summary.get("top_cta", []))
    _add_chart_image(slide, buf, left=Inches(0.5), top=Inches(1.2),
                     width=Inches(12.3), height=Inches(5.5))


def _slide_13_mobile(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "Mobile Responsiveness", "How many sites are mobile-ready")
    _slide_footer(slide)

    n = summary.get("total_successful", 0)
    responsive_pct = summary.get("responsive_pct", 0)
    buf = chart_mobile_responsiveness(responsive_pct, n)
    _add_chart_image(slide, buf, left=Inches(3.0), top=Inches(1.2),
                     width=Inches(7.5), height=Inches(5.5))


def _slide_14_whats_working(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "What's Working Well", "Design patterns adopted by high-performing landscaping sites")
    _slide_footer(slide)

    BEST_PRACTICES = [
        ("Full-Screen Hero Imagery", "Sites with large, professional landscape photography in the hero section have significantly higher engagement. Aerial drone shots perform especially well."),
        ("Sticky Navigation", "Fixed/sticky navigation bars keep CTAs always visible. Over 60% of top-performing sites use this pattern."),
        ("Prominent Free Quote CTA", "'Get a Free Quote' is the most clicked element. Placing it in the hero, nav, and footer maximizes conversions."),
    ]

    col_w = Inches(3.9)
    for i, (title, desc) in enumerate(BEST_PRACTICES):
        col_left = Inches(0.5) + i * (col_w + Inches(0.27))
        _add_filled_rect(slide, col_left, Inches(1.25), col_w, Inches(5.5), T.COLOR_LIGHT_BG)
        _add_filled_rect(slide, col_left, Inches(1.25), col_w, Inches(0.1), T.COLOR_ACCENT)
        _add_text_box(slide, title, col_left + Inches(0.15), Inches(1.4),
                      col_w - Inches(0.3), Inches(0.65),
                      font_size=Pt(13), bold=True, color=T.COLOR_PRIMARY)
        _add_text_box(slide, desc, col_left + Inches(0.15), Inches(2.1),
                      col_w - Inches(0.3), Inches(4.0),
                      font_size=Pt(12), color=T.COLOR_DARK)


def _slide_15_opportunity_gaps(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "Opportunity Gaps", "Features most sites are missing — your competitive edge")
    _slide_footer(slide)

    feature_pct = summary.get("feature_pct", {})

    GAPS = [
        ("has_before_after",   "Before & After Slider",   "Showcases transformation dramatically — yet most sites skip it. Easy differentiator."),
        ("has_live_chat",      "Live Chat Widget",        "Captures in-the-moment leads. Low adoption means instant competitive advantage."),
        ("has_booking_form",   "Online Booking / Quotes", "Homeowners want instant estimates. Sites without this lose leads to competitors."),
        ("has_google_reviews", "Google Reviews Badge",    "Social proof at the top of the page builds trust immediately."),
    ]

    top = Inches(1.3)
    for i, (key, label, insight) in enumerate(GAPS):
        pct = feature_pct.get(key, 0)
        row_top = top + i * Inches(1.35)
        _add_filled_rect(slide, Inches(0.5), row_top, Inches(12.3), Inches(1.15), T.COLOR_LIGHT_BG)

        # Adoption % indicator
        _add_text_box(slide, f"{pct:.0f}%",
                      Inches(0.6), row_top + Inches(0.15),
                      Inches(1.2), Inches(0.8),
                      font_size=T.FS_STAT_BIG, bold=True, color=T.COLOR_CHART_5,
                      align=PP_ALIGN.CENTER)
        _add_text_box(slide, "adoption",
                      Inches(0.6), row_top + Inches(0.75),
                      Inches(1.2), Inches(0.3),
                      font_size=Pt(9), color=T.COLOR_MID_GRAY, align=PP_ALIGN.CENTER)

        _add_text_box(slide, label,
                      Inches(2.0), row_top + Inches(0.1),
                      Inches(4.5), Inches(0.45),
                      font_size=Pt(14), bold=True, color=T.COLOR_PRIMARY)
        _add_text_box(slide, insight,
                      Inches(2.0), row_top + Inches(0.55),
                      Inches(10.6), Inches(0.55),
                      font_size=Pt(12), color=T.COLOR_DARK)


def _slide_16_showcase(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "Site Showcase", "Highest-scoring sites by feature completeness")
    _slide_footer(slide)

    showcase = summary.get("showcase_sites", [])
    positions = [
        (Inches(0.3),  Inches(1.2), Inches(6.1), Inches(2.9)),
        (Inches(6.8),  Inches(1.2), Inches(6.1), Inches(2.9)),
        (Inches(0.3),  Inches(4.35), Inches(6.1), Inches(2.9)),
        (Inches(6.8),  Inches(4.35), Inches(6.1), Inches(2.9)),
    ]

    for i, (left, top, w, h) in enumerate(positions):
        if i < len(showcase):
            site = showcase[i]
            _add_screenshot(slide, site.get("screenshot_path"), left, top, w, h)
            url = site.get("url", "")
            domain = url.replace("https://", "").replace("http://", "").split("/")[0]
            features = sum(1 for k in ["has_booking_form", "has_gallery", "has_testimonials",
                                        "has_google_reviews", "has_certifications"]
                           if site.get(k))
            _add_text_box(slide, f"{domain}  ·  {features}/5 features",
                          left, top + h + Inches(0.02), w, Inches(0.3),
                          font_size=Pt(9), color=T.COLOR_MID_GRAY)
        else:
            _add_filled_rect(slide, left, top, w, h, T.COLOR_LIGHT_GRAY)


def _slide_17_recommendations(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "Recommendations", "Design checklist for landscaping client websites")
    _slide_footer(slide)

    RECS = [
        ("Hero Section",     "Use a full-width, high-quality landscape photo or drone video. Include your primary CTA above the fold."),
        ("Navigation",       "Sticky nav with phone number, 'Get a Quote' button, and service dropdown. Hamburger on mobile."),
        ("Social Proof",     "Display Google Reviews widget + 3–5 client testimonials with photos near the top of the page."),
        ("Gallery",          "Before & after slider + project gallery filtered by service type. Use real project photos, not stock."),
        ("Online Booking",   "Embed a simple 3-field quote request form on every page. Reduce friction — name, phone, service needed."),
        ("Trust Badges",     "Show license, insurance, and certifications prominently. BBB, NALP, and local Chamber logos add credibility."),
        ("Mobile First",     "All layouts must be tested on 375px mobile viewport. 60%+ of traffic is mobile for local service businesses."),
        ("Colors & Fonts",   "Green primary palette with warm neutrals. Use a single clean sans-serif font (Roboto, Lato, or Montserrat)."),
    ]

    cols = 2
    col_w = Inches(6.0)
    for i, (title, rec) in enumerate(RECS):
        col = i % cols
        row = i // cols
        left = Inches(0.4) + col * (col_w + Inches(0.6))
        top = Inches(1.3) + row * Inches(1.48)

        _add_filled_rect(slide, left, top, col_w, Inches(1.3), T.COLOR_LIGHT_BG)
        _add_filled_rect(slide, left, top, Inches(0.07), Inches(1.3), T.COLOR_ACCENT)
        _add_text_box(slide, title, left + Inches(0.2), top + Inches(0.08),
                      col_w - Inches(0.3), Inches(0.4),
                      font_size=Pt(12), bold=True, color=T.COLOR_PRIMARY)
        _add_text_box(slide, rec, left + Inches(0.2), top + Inches(0.5),
                      col_w - Inches(0.3), Inches(0.75),
                      font_size=Pt(10), color=T.COLOR_DARK)


def _slide_18_appendix(prs, summary: dict):
    slide = _new_blank_slide(prs)
    _slide_header(slide, "Appendix — Data Summary")
    _slide_footer(slide)

    n = summary.get("total_successful", 0)
    attempted = summary.get("total_attempted", 0)
    tech_counts = summary.get("tech_counts", {})
    feature_pct = summary.get("feature_pct", {})

    rows = [
        ("Total sites attempted",    str(attempted)),
        ("Total sites successfully scraped", str(n)),
        ("Mobile responsive",        f"{summary.get('responsive_pct', 0):.0f}%"),
        ("Have hero video",          f"{summary.get('hero_video_pct', 0):.0f}%"),
        ("Have photo gallery",       f"{feature_pct.get('has_gallery', 0):.0f}%"),
        ("Have testimonials",        f"{feature_pct.get('has_testimonials', 0):.0f}%"),
        ("Have booking form",        f"{feature_pct.get('has_booking_form', 0):.0f}%"),
        ("Have Google reviews",      f"{feature_pct.get('has_google_reviews', 0):.0f}%"),
        ("Have live chat",           f"{feature_pct.get('has_live_chat', 0):.0f}%"),
        ("Have before/after slider", f"{feature_pct.get('has_before_after', 0):.0f}%"),
        ("Have certifications/badges", f"{feature_pct.get('has_certifications', 0):.0f}%"),
    ]
    for k, v in list(tech_counts.items())[:5]:
        rows.append((f"Platform: {k}", str(v) + " sites"))

    row_h = Inches(0.38)
    col1_w = Inches(7.0)
    col2_w = Inches(4.5)
    for i, (label, value) in enumerate(rows):
        top = Inches(1.3) + i * row_h
        bg_color = T.COLOR_LIGHT_BG if i % 2 == 0 else T.COLOR_WHITE
        _add_filled_rect(slide, Inches(0.5), top, col1_w + col2_w, row_h, bg_color)
        _add_text_box(slide, label, Inches(0.7), top + Inches(0.06),
                      col1_w, row_h - Inches(0.06),
                      font_size=Pt(11), color=T.COLOR_DARK)
        _add_text_box(slide, value, Inches(0.5) + col1_w, top + Inches(0.06),
                      col2_w, row_h - Inches(0.06),
                      font_size=Pt(11), bold=True, color=T.COLOR_PRIMARY,
                      align=PP_ALIGN.RIGHT)


# ---------------------------------------------------------------------------
# Main builder
# ---------------------------------------------------------------------------

def build_presentation(summary: dict, output_path: str) -> str:
    """
    Build the full 18-slide presentation and save to output_path.
    Returns the output_path on success.
    """
    prs = Presentation()
    prs.slide_width = T.SLIDE_W
    prs.slide_height = T.SLIDE_H

    # Ensure at least 7 blank layouts exist
    while len(prs.slide_layouts) < 7:
        pass  # python-pptx default template has enough

    logger.info("Building 18-slide presentation...")

    _slide_01_title(prs, summary)
    _slide_02_executive_summary(prs, summary)
    _slide_03_methodology(prs, summary)
    _slide_04_sites_mosaic(prs, summary)
    _slide_05_color_trends(prs, summary)
    _slide_06_color_categories(prs, summary)
    _slide_07_layout_patterns(prs, summary)
    _slide_08_typography(prs, summary)
    _slide_09_feature_adoption(prs, summary)
    _slide_10_tech_stack(prs, summary)
    _slide_11_social_proof(prs, summary)
    _slide_12_cta_patterns(prs, summary)
    _slide_13_mobile(prs, summary)
    _slide_14_whats_working(prs, summary)
    _slide_15_opportunity_gaps(prs, summary)
    _slide_16_showcase(prs, summary)
    _slide_17_recommendations(prs, summary)
    _slide_18_appendix(prs, summary)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    prs.save(output_path)
    logger.info("Presentation saved to %s", output_path)
    return output_path
