"""
Slide theme constants: colors, fonts, layout measurements.
All measurements are in EMU (English Metric Units) unless noted.
1 inch = 914400 EMU.
"""
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor

# ---------------------------------------------------------------------------
# Brand palette
# ---------------------------------------------------------------------------
COLOR_PRIMARY     = RGBColor(0x1B, 0x5E, 0x20)   # Deep forest green
COLOR_SECONDARY   = RGBColor(0x33, 0x69, 0x1E)   # Olive green
COLOR_ACCENT      = RGBColor(0x8B, 0xC3, 0x4A)   # Bright lime green
COLOR_DARK        = RGBColor(0x1A, 0x1A, 0x1A)   # Near-black text
COLOR_LIGHT_BG    = RGBColor(0xF5, 0xF7, 0xF0)   # Off-white background
COLOR_WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
COLOR_LIGHT_GRAY  = RGBColor(0xE0, 0xE0, 0xE0)
COLOR_MID_GRAY    = RGBColor(0x75, 0x75, 0x75)
COLOR_CHART_1     = RGBColor(0x1B, 0x5E, 0x20)
COLOR_CHART_2     = RGBColor(0x43, 0xA0, 0x47)
COLOR_CHART_3     = RGBColor(0xA5, 0xD6, 0xA7)
COLOR_CHART_4     = RGBColor(0xFF, 0xB3, 0x00)
COLOR_CHART_5     = RGBColor(0xF4, 0x43, 0x36)
COLOR_CHART_6     = RGBColor(0x42, 0xA5, 0xF5)

# matplotlib-compatible hex strings (for chart generation)
CHART_COLORS = [
    "#1B5E20", "#43A047", "#A5D6A7", "#FFB300",
    "#F44336", "#42A5F5", "#AB47BC", "#78909C",
]

# ---------------------------------------------------------------------------
# Fonts
# ---------------------------------------------------------------------------
FONT_TITLE    = "Calibri"
FONT_HEADING  = "Calibri"
FONT_BODY     = "Calibri"

# ---------------------------------------------------------------------------
# Slide dimensions (widescreen 16:9)
# ---------------------------------------------------------------------------
SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)

# ---------------------------------------------------------------------------
# Reusable layout helpers
# ---------------------------------------------------------------------------
MARGIN = Inches(0.5)
TITLE_TOP    = Inches(0.3)
TITLE_HEIGHT = Inches(0.8)
CONTENT_TOP  = Inches(1.25)
CONTENT_H    = Inches(5.7)
FOOTER_TOP   = Inches(6.9)
FOOTER_H     = Inches(0.4)

# ---------------------------------------------------------------------------
# Font size constants (in points)
# ---------------------------------------------------------------------------
FS_SLIDE_TITLE  = Pt(32)
FS_SECTION_HEAD = Pt(24)
FS_BODY         = Pt(14)
FS_SMALL        = Pt(11)
FS_FOOTER       = Pt(9)
FS_STAT_BIG     = Pt(48)
FS_STAT_LABEL   = Pt(14)
