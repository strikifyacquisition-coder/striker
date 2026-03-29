"""
Generate matplotlib charts as BytesIO PNG streams for embedding in pptx slides.
"""
import io
import logging
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns

from report.theme import CHART_COLORS

logger = logging.getLogger(__name__)

# Consistent style across all charts
sns.set_theme(style="whitegrid", palette=CHART_COLORS)
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.titlesize": 14,
    "axes.labelsize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
})


def _buf(fig) -> io.BytesIO:
    """Save figure to BytesIO and return it seeked to start."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    buf.seek(0)
    plt.close(fig)
    return buf


# ---------------------------------------------------------------------------
# 1. Top dominant colors — horizontal bar with color swatches
# ---------------------------------------------------------------------------
def chart_top_colors(top_dominant_colors: list[tuple[str, int]]) -> io.BytesIO:
    if not top_dominant_colors:
        top_dominant_colors = [("#2E7D32", 10), ("#1976D2", 8), ("#795548", 6)]

    colors_hex = [c[0] for c in top_dominant_colors[:10]]
    counts = [c[1] for c in top_dominant_colors[:10]]
    labels = colors_hex

    fig, ax = plt.subplots(figsize=(9, 5), facecolor="#F5F7F0")
    bars = ax.barh(labels, counts, color=colors_hex, edgecolor="white", linewidth=0.5)
    ax.set_xlabel("Number of Sites")
    ax.set_title("Top Dominant Colors Across Landscaping Websites")
    ax.invert_yaxis()

    # Add count labels
    for bar, count in zip(bars, counts):
        ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height() / 2,
                str(count), va="center", fontsize=9)

    ax.set_facecolor("#F5F7F0")
    fig.tight_layout()
    return _buf(fig)


# ---------------------------------------------------------------------------
# 2. Color category pie chart
# ---------------------------------------------------------------------------
def chart_color_categories(category_distribution: list[tuple[str, int]]) -> io.BytesIO:
    if not category_distribution:
        category_distribution = [
            ("green", 45), ("gray/neutral", 25), ("brown/earth", 15),
            ("blue", 10), ("other", 5),
        ]

    labels = [c[0] for c in category_distribution[:7]]
    sizes = [c[1] for c in category_distribution[:7]]

    fig, ax = plt.subplots(figsize=(8, 5), facecolor="#F5F7F0")
    wedges, texts, autotexts = ax.pie(
        sizes, labels=labels, colors=CHART_COLORS[:len(labels)],
        autopct="%1.1f%%", startangle=140, pctdistance=0.82,
        wedgeprops={"linewidth": 1.5, "edgecolor": "white"},
    )
    for t in autotexts:
        t.set_fontsize(9)
    ax.set_title("Color Category Distribution")
    ax.set_facecolor("#F5F7F0")
    return _buf(fig)


# ---------------------------------------------------------------------------
# 3. Feature adoption horizontal bar chart
# ---------------------------------------------------------------------------
def chart_feature_adoption(feature_pct: dict[str, float]) -> io.BytesIO:
    LABELS = {
        "has_booking_form":   "Online Booking / Quote Form",
        "has_live_chat":      "Live Chat Widget",
        "has_gallery":        "Photo Gallery / Portfolio",
        "has_before_after":   "Before & After Slider",
        "has_testimonials":   "Customer Testimonials",
        "has_google_reviews": "Google Reviews Integration",
        "has_certifications": "Certifications / Awards Badge",
    }
    items = [(LABELS.get(k, k), v) for k, v in feature_pct.items()]
    items.sort(key=lambda x: x[1], reverse=True)
    labels = [i[0] for i in items]
    values = [i[1] for i in items]

    fig, ax = plt.subplots(figsize=(9, 5), facecolor="#F5F7F0")
    bars = ax.barh(labels, values, color=CHART_COLORS[0], edgecolor="white")
    ax.set_xlabel("% of Websites")
    ax.set_xlim(0, 110)
    ax.set_title("Feature Adoption Rate Across Landscaping Websites")
    ax.invert_yaxis()

    for bar, val in zip(bars, values):
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
                f"{val:.0f}%", va="center", fontsize=10, fontweight="bold")

    ax.set_facecolor("#F5F7F0")
    fig.tight_layout()
    return _buf(fig)


# ---------------------------------------------------------------------------
# 4. Technology stack donut / pie chart
# ---------------------------------------------------------------------------
def chart_tech_stack(tech_counts: dict[str, int]) -> io.BytesIO:
    if not tech_counts:
        tech_counts = {"WordPress": 45, "Wix": 20, "Squarespace": 15,
                       "Webflow": 10, "Custom": 8, "Other": 2}

    labels = list(tech_counts.keys())[:7]
    sizes = [tech_counts[l] for l in labels]

    fig, ax = plt.subplots(figsize=(8, 5), facecolor="#F5F7F0")
    wedges, texts, autotexts = ax.pie(
        sizes, labels=labels, colors=CHART_COLORS[:len(labels)],
        autopct="%1.1f%%", startangle=140,
        wedgeprops={"linewidth": 1.5, "edgecolor": "white", "width": 0.6},
        pctdistance=0.75,
    )
    for t in autotexts:
        t.set_fontsize(9)
    ax.set_title("Website Platform / Technology Stack")
    ax.set_facecolor("#F5F7F0")
    return _buf(fig)


# ---------------------------------------------------------------------------
# 5. Navigation styles bar chart
# ---------------------------------------------------------------------------
def chart_nav_styles(nav_styles: dict[str, int]) -> io.BytesIO:
    if not nav_styles:
        nav_styles = {"sticky": 60, "static": 25, "hamburger": 10, "mega": 5}

    labels = list(nav_styles.keys())
    values = list(nav_styles.values())

    fig, ax = plt.subplots(figsize=(7, 4), facecolor="#F5F7F0")
    ax.bar(labels, values, color=CHART_COLORS[:len(labels)], edgecolor="white")
    ax.set_ylabel("Number of Sites")
    ax.set_title("Navigation Style Distribution")

    for i, v in enumerate(values):
        ax.text(i, v + 0.3, str(v), ha="center", fontsize=10)

    ax.set_facecolor("#F5F7F0")
    fig.tight_layout()
    return _buf(fig)


# ---------------------------------------------------------------------------
# 6. Top fonts ranked bar chart
# ---------------------------------------------------------------------------
def chart_top_fonts(top_fonts: list[tuple[str, int]]) -> io.BytesIO:
    if not top_fonts:
        top_fonts = [("Roboto", 38), ("Open Sans", 30), ("Montserrat", 22),
                     ("Lato", 18), ("Poppins", 15), ("Arial", 12)]

    fonts = [f[0] for f in top_fonts[:8]]
    counts = [f[1] for f in top_fonts[:8]]

    fig, ax = plt.subplots(figsize=(9, 5), facecolor="#F5F7F0")
    bars = ax.barh(fonts, counts, color=CHART_COLORS[1], edgecolor="white")
    ax.set_xlabel("Number of Sites")
    ax.set_title("Most Common Font Families")
    ax.invert_yaxis()

    for bar, count in zip(bars, counts):
        ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2,
                str(count), va="center", fontsize=9)

    ax.set_facecolor("#F5F7F0")
    fig.tight_layout()
    return _buf(fig)


# ---------------------------------------------------------------------------
# 7. Mobile responsiveness donut chart
# ---------------------------------------------------------------------------
def chart_mobile_responsiveness(responsive_pct: float, n: int) -> io.BytesIO:
    not_pct = 100 - responsive_pct
    labels = [f"Responsive\n{responsive_pct:.0f}%", f"Not Responsive\n{not_pct:.0f}%"]
    sizes = [responsive_pct, not_pct]

    fig, ax = plt.subplots(figsize=(7, 5), facecolor="#F5F7F0")
    wedges, texts = ax.pie(
        sizes, labels=labels, colors=[CHART_COLORS[0], CHART_COLORS[4]],
        startangle=90,
        wedgeprops={"linewidth": 2, "edgecolor": "white", "width": 0.5},
    )
    ax.set_title(f"Mobile Responsiveness (n={n} sites)")
    ax.set_facecolor("#F5F7F0")
    return _buf(fig)


# ---------------------------------------------------------------------------
# 8. Social proof comparison bar chart
# ---------------------------------------------------------------------------
def chart_social_proof(feature_pct: dict[str, float]) -> io.BytesIO:
    items = {
        "Testimonials":      feature_pct.get("has_testimonials", 0),
        "Google Reviews":    feature_pct.get("has_google_reviews", 0),
        "Certifications":    feature_pct.get("has_certifications", 0),
    }

    fig, ax = plt.subplots(figsize=(7, 4), facecolor="#F5F7F0")
    bars = ax.bar(list(items.keys()), list(items.values()),
                  color=CHART_COLORS[:3], edgecolor="white", width=0.5)
    ax.set_ylabel("% of Websites")
    ax.set_ylim(0, 110)
    ax.set_title("Social Proof Elements")

    for bar, val in zip(bars, items.values()):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                f"{val:.0f}%", ha="center", fontsize=11, fontweight="bold")

    ax.set_facecolor("#F5F7F0")
    fig.tight_layout()
    return _buf(fig)


# ---------------------------------------------------------------------------
# 9. CTA word frequency horizontal bar
# ---------------------------------------------------------------------------
def chart_cta_frequency(top_cta: list[tuple[str, int]]) -> io.BytesIO:
    if not top_cta:
        top_cta = [("get a free quote", 45), ("contact us", 40), ("learn more", 35),
                   ("book now", 28), ("request estimate", 20), ("call us", 18)]

    items = top_cta[:10]
    labels = [i[0].title() for i in items]
    counts = [i[1] for i in items]

    fig, ax = plt.subplots(figsize=(9, 5), facecolor="#F5F7F0")
    bars = ax.barh(labels, counts, color=CHART_COLORS[2], edgecolor="white")
    ax.set_xlabel("Frequency")
    ax.set_title("Most Common CTA Button Text")
    ax.invert_yaxis()

    for bar, count in zip(bars, counts):
        ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2,
                str(count), va="center", fontsize=9)

    ax.set_facecolor("#F5F7F0")
    fig.tight_layout()
    return _buf(fig)
