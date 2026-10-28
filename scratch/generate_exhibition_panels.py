"""
generate_exhibition_panels.py
Comprehensive generator for INVEST IQ Exhibition Cardboard Chart Assets:
- 16 High-Resolution 300 DPI Individual Component Panels
- 1 Ultra-Wide Master Landscape Exhibition Cardboard Poster (6-ft x 3.5-ft ratio)
- Print-Ready Multi-Page PDF for physical cardboard cutout and assembly
Strictly adheres to:
- No Prophet anywhere (Phase 7 2-model ensemble + 5 active models)
- Real technical formulas, true architecture, zero invented metrics
- Cybernetic dark HUD aesthetic (Dark Navy, Electric Cyan, Neon Purple, Clean White)
"""

import os
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.lines as lines
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Image as RLImage, PageBreak, Spacer, Paragraph
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

# Paths
BASE_DIR = Path(r"c:\md_salman\INVEST_IQ")
OUT_DIR = BASE_DIR / "exhibition_chart_assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)
BRAIN_DIR = Path(r"C:\Users\MD SALMAN.A\.gemini\antigravity-ide\brain\ad7c1ce9-99ba-4b61-a12f-ede2de91900f")

BANNER_PATH = BRAIN_DIR / "invest_iq_header_banner_1792027029593.jpg"
SCREENSHOT_PATH = BRAIN_DIR / "invest_iq_homepage_1792026805840.png"
SCREENSHOT_SCROLLED = BRAIN_DIR / "invest_iq_scrolled_1_1792026825287.png"

# Color Palette (Dark Cybernetic HUD)
BG_DARK = "#050814"
BG_CARD = "#0A1128"
BG_INNER = "#0F1A3A"
CYAN = "#00F2FE"
CYAN_GLOW = "#00C2CB"
PURPLE = "#8B5CF6"
PURPLE_GLOW = "#7928CA"
GREEN = "#10B981"
YELLOW = "#F59E0B"
RED = "#EF4444"
TEXT_WHITE = "#FFFFFF"
TEXT_MUTED = "#94A3B8"
TEXT_SUB = "#38BDF8"

def create_panel_base(panel_num, title, section_name):
    fig, ax = plt.subplots(figsize=(10, 7.5), dpi=300)
    fig.patch.set_facecolor(BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Card border with rounded corners
    border = patches.FancyBboxPatch(
        (2, 2), 96, 96,
        boxstyle="round,pad=0.5,rounding_size=2.5",
        facecolor=BG_CARD,
        edgecolor=CYAN,
        linewidth=2.5,
        zorder=1
    )
    ax.add_patch(border)

    # Top Header Banner
    header = patches.FancyBboxPatch(
        (3, 87), 94, 10,
        boxstyle="round,pad=0.2,rounding_size=1.5",
        facecolor=BG_INNER,
        edgecolor=PURPLE,
        linewidth=1.5,
        zorder=2
    )
    ax.add_patch(header)

    # Section Tag
    ax.text(
        6, 94.5,
        f"SECTION: {section_name.upper()}  |  PANEL {panel_num:02d}",
        color=CYAN,
        fontsize=8.5,
        weight='bold',
        zorder=3
    )

    # Title
    ax.text(
        6, 89.5,
        title.upper(),
        color=TEXT_WHITE,
        fontsize=13,
        weight='heavy',
        zorder=3
    )

    # Bottom Footer
    ax.text(
        5, 3.8,
        "INVEST IQ  •  VTU B.E. (AIML) 2026–2027  •  SAMPOORNA INSTITUTE OF TECHNOLOGY & RESEARCH",
        color=TEXT_MUTED,
        fontsize=7.5,
        weight='medium',
        zorder=3
    )

    return fig, ax

print("Writing individual panel generators...")
