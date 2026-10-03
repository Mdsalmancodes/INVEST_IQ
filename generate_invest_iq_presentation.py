"""
INVEST IQ - VTU 7th Semester Major Project Internal-1 Presentation Generator
ULTRA-PREMIUM AI / FINTECH REDESIGN & UPGRADE
- Immersive 3D Visual Assets from project public/ & downloads/
- Actual 3D INVEST IQ Logo & Symbol (metallic Q, rising bars, glowing teal arrow)
- Widescreen 3D Banner & Candlestick Particle Wave
- Real Project Screenshots on Slide 15 (FastAPI Swagger, AAPL Prediction JSON, Next.js Web UI)
- Official VTU Seal and SITAR College Logo on Cover Slide
- Deep Obsidian (#02070D, #04121B), Electric Cyan (#00F0FF), Emerald Teal (#00FFC2)
- Zero synthetic data claims, zero invented accuracies, 100% verified technical facts
"""

import sys
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# ==========================================
# PALETTE DEFINITIONS (Deep Obsidian Fintech)
# ==========================================
BG_OBSIDIAN = RGBColor(2, 7, 13)        # Primary Obsidian #02070D
BG_OBSIDIAN_ALT = RGBColor(4, 18, 27)   # Dark Deep Blue #04121B
BG_CARD = RGBColor(11, 19, 32)          # Glass Panel Navy #0B1320
BG_CARD_LIGHT = RGBColor(18, 30, 50)    # Elevated Glass Card #121E32
BG_CARD_ALT = RGBColor(8, 14, 24)       # Deep Floor Card #080E18

BORDER_SLATE = RGBColor(28, 44, 70)     # Subtle Border #1C2C46
BORDER_CYAN = RGBColor(0, 240, 255)     # Glowing Cyan #00F0FF
BORDER_TEAL = RGBColor(0, 255, 194)     # Mint Teal #00FFC2

ACCENT_CYAN = RGBColor(0, 240, 255)     # Electric Neon Cyan #00F0FF
ACCENT_TEAL = RGBColor(0, 255, 194)     # Mint Teal #00FFC2
ACCENT_BLUE = RGBColor(56, 189, 248)    # Sky Blue #38BDF8
ACCENT_PURPLE = RGBColor(129, 140, 248) # AI Indigo/Purple #818CF8
ACCENT_AMBER = RGBColor(251, 191, 36)   # Amber Alert #FBBF24

TEXT_WHITE = RGBColor(248, 250, 252)    # Crisp Pure White #F8FAFC
TEXT_PRIMARY = RGBColor(226, 232, 240)  # Primary Off-White #E2E8F0
TEXT_MUTED = RGBColor(148, 163, 184)    # Slate Gray #94A3B8
TEXT_DIM = RGBColor(100, 116, 139)      # Dim Slate #64748B

# Milestone Status Colors:
STATUS_GREEN_BG = RGBColor(6, 78, 59)    # Deep Emerald #064E3B
STATUS_GREEN_TXT = RGBColor(52, 211, 153)# Mint Green #34D399 (VERIFIED / IMPLEMENTED / PASS)

STATUS_AMBER_BG = RGBColor(120, 53, 15)  # Deep Amber #78350F
STATUS_AMBER_TXT = RGBColor(251, 191, 36)# Bright Amber #FBBF24 (INTEGRATION / VALIDATION IN PROGRESS)

STATUS_BLUE_BG = RGBColor(30, 58, 138)   # Deep Navy #1E3A8A
STATUS_BLUE_TXT = RGBColor(96, 165, 250) # Sky Blue #60A5FA (PLANNED / VALIDATION NEXT PHASE)

FONT_MAIN = "Segoe UI"

# Project Real Asset Paths:
ROOT = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(ROOT, "apps", "web", "public", "invest-iq-logo.png")
BANNER_PATH = os.path.join(ROOT, "apps", "web", "public", "invest-iq-banner.png")
CARD1_PATH = os.path.join(ROOT, "apps", "web", "public", "card1.png")
BRAIN_3D_PATH = os.path.join(ROOT, "downloads", "ChatGPT Image Sep 18, 2026, 03_08_44 PM.png")
PIE_3D_PATH = os.path.join(ROOT, "downloads", "ChatGPT Image Sep 18, 2026, 04_46_28 PM.png")
SENTIMENT_3D_PATH = os.path.join(ROOT, "downloads", "ChatGPT Image Sep 18, 2026, 04_36_33 PM.png")
SHIELD_3D_PATH = os.path.join(ROOT, "downloads", "ChatGPT Image Sep 18, 2026, 04_46_51 PM.png")
ALERTS_3D_PATH = os.path.join(ROOT, "downloads", "ChatGPT Image Sep 18, 2026, 04_46_38 PM.png")
VTU_SEAL_PATH = os.path.join(ROOT, "downloads", "extracted_docx", "word", "media", "image1.png")
SITAR_LOGO_PATH = os.path.join(ROOT, "downloads", "extracted_docx", "word", "media", "image2.jpeg")

# Slide 15 Real Screenshots:
SCREEN_SWAGGER = os.path.join(ROOT, "scratch", "slide15_swagger.png")
SCREEN_AAPL_PRED = os.path.join(ROOT, "scratch", "slide15_aapl_prediction.png")
SCREEN_NEXTJS_UI = os.path.join(ROOT, "scratch", "slide15_nextjs_ui.png")


# ==========================================
# SLIDE BUILDER HELPER FUNCTIONS
# ==========================================

def create_base_presentation():
    """Initializes a 16:9 widescreen presentation."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def add_dark_slide(prs):
    """Adds a slide with solid obsidian background."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG_OBSIDIAN
    bg.line.color.rgb = BG_OBSIDIAN
    bg.line.width = Pt(0)
    return slide


def add_header(slide, category_tag, title_text, subtitle_text=None, show_mini_logo=True):
    """Creates a consistent, ultra-premium header across content slides."""
    # Top Category Tag / Breadcrumb
    tag_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(10.5), Inches(0.3))
    tf_tag = tag_box.text_frame
    tf_tag.word_wrap = True
    tf_tag.margin_left = tf_tag.margin_right = tf_tag.margin_top = tf_tag.margin_bottom = 0
    p_tag = tf_tag.paragraphs[0]
    p_tag.text = category_tag.upper()
    p_tag.font.name = FONT_MAIN
    p_tag.font.size = Pt(9.5)
    p_tag.font.bold = True
    p_tag.font.color.rgb = ACCENT_CYAN

    # Main Slide Title
    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.68), Inches(10.5), Inches(0.55))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    tf_title.margin_left = tf_title.margin_right = tf_title.margin_top = tf_title.margin_bottom = 0
    p_title = tf_title.paragraphs[0]
    p_title.text = title_text
    p_title.font.name = FONT_MAIN
    p_title.font.size = Pt(22)
    p_title.font.bold = True
    p_title.font.color.rgb = TEXT_WHITE

    # Cyan Accent Underline
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.25), Inches(2.6), Inches(0.035))
    line.fill.solid()
    line.fill.fore_color.rgb = ACCENT_CYAN
    line.line.color.rgb = ACCENT_CYAN

    # Optional Subtitle
    if subtitle_text:
        sub_box = slide.shapes.add_textbox(Inches(3.55), Inches(1.15), Inches(8.2), Inches(0.35))
        tf_sub = sub_box.text_frame
        tf_sub.word_wrap = True
        tf_sub.margin_left = tf_sub.margin_right = tf_sub.margin_top = tf_sub.margin_bottom = 0
        p_sub = tf_sub.paragraphs[0]
        p_sub.text = subtitle_text
        p_sub.font.name = FONT_MAIN
        p_sub.font.size = Pt(11)
        p_sub.font.color.rgb = TEXT_MUTED

    # Real Mini Invest IQ Emblem in top-right corner
    if show_mini_logo and os.path.exists(LOGO_PATH):
        try:
            slide.shapes.add_picture(LOGO_PATH, Inches(12.0), Inches(0.38), Inches(0.82), Inches(0.82))
        except Exception:
            pass


def add_footer(slide, slide_num, total_slides=17):
    """Creates a clean bottom footer with academic and institutional attribution."""
    div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(6.85), Inches(11.733), Inches(0.015))
    div.fill.solid()
    div.fill.fore_color.rgb = BORDER_SLATE
    div.line.color.rgb = BORDER_SLATE

    # Footer Left
    left_box = slide.shapes.add_textbox(Inches(0.8), Inches(6.92), Inches(5.5), Inches(0.3))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    tf_l.margin_left = tf_l.margin_right = tf_l.margin_top = tf_l.margin_bottom = 0
    p_l = tf_l.paragraphs[0]
    p_l.text = "INVEST IQ — Intelligent Stock Market Prediction & Decision Support System"
    p_l.font.name = FONT_MAIN
    p_l.font.size = Pt(9)
    p_l.font.color.rgb = TEXT_MUTED

    # Footer Center
    mid_box = slide.shapes.add_textbox(Inches(6.0), Inches(6.92), Inches(4.5), Inches(0.3))
    tf_m = mid_box.text_frame
    tf_m.word_wrap = True
    tf_m.margin_left = tf_m.margin_right = tf_m.margin_top = tf_m.margin_bottom = 0
    p_m = tf_m.paragraphs[0]
    p_m.alignment = PP_ALIGN.CENTER
    p_m.text = "Dept. of CSE (AI & ML) | SITAR Channapatna"
    p_m.font.name = FONT_MAIN
    p_m.font.size = Pt(9)
    p_m.font.color.rgb = TEXT_MUTED

    # Footer Right
    right_box = slide.shapes.add_textbox(Inches(10.533), Inches(6.92), Inches(2.0), Inches(0.3))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    tf_r.margin_left = tf_r.margin_right = tf_r.margin_top = tf_r.margin_bottom = 0
    p_r = tf_r.paragraphs[0]
    p_r.alignment = PP_ALIGN.RIGHT
    p_r.text = f"Internal-1 | Slide {slide_num} of {total_slides}"
    p_r.font.name = FONT_MAIN
    p_r.font.size = Pt(9)
    p_r.font.color.rgb = ACCENT_CYAN


def add_card(slide, left, top, width, height, bg_color=BG_CARD, border_color=BORDER_SLATE, border_width=1):
    """Draws a rounded rectangular card container for structured content."""
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    if border_color:
        card.line.color.rgb = border_color
        card.line.width = Pt(border_width)
    else:
        card.line.color.rgb = bg_color
        card.line.width = Pt(0)
    return card


def add_badge(slide, left, top, width, height, text, bg_color, text_color, font_size=Pt(9)):
    """Draws a compact status badge."""
    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    badge.fill.solid()
    badge.fill.fore_color.rgb = bg_color
    badge.line.color.rgb = bg_color
    badge.line.width = Pt(0)
    tf = badge.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = PP_ALIGN.CENTER
    p.font.name = FONT_MAIN
    p.font.size = font_size
    p.font.bold = True
    p.font.color.rgb = text_color
    return badge


# ==========================================
# SLIDE BUILDERS (1 to 17)
# ==========================================

def build_slide_1(prs):
    """SLIDE 1 — COVER PAGE (Cinematic 3D hero with actual Invest IQ emblem, VTU seal, and SITAR logo)."""
    slide = add_dark_slide(prs)

    # 1. Background Cinematic Banner (Widescreen 3D candlestick wave)
    if os.path.exists(BANNER_PATH):
        try:
            slide.shapes.add_picture(BANNER_PATH, 0, 0, Inches(13.333), Inches(4.2))
        except Exception:
            pass

    # 2. Translucent Dark Obsidian Glass Overlay
    overlay = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    overlay.fill.solid()
    overlay.fill.fore_color.rgb = BG_OBSIDIAN
    # In python-pptx we simulate dark obsidian overlay by card layers
    overlay.line.color.rgb = BG_OBSIDIAN
    overlay.line.width = Pt(0)

    # Re-place banner with sleek positioning
    if os.path.exists(BANNER_PATH):
        try:
            slide.shapes.add_picture(BANNER_PATH, Inches(0.8), Inches(1.15), Inches(11.733), Inches(2.85))
        except Exception:
            pass

    # Top Cyan Accent Line
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.08))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = ACCENT_CYAN
    top_bar.line.color.rgb = ACCENT_CYAN

    # VTU Seal on Top Left
    if os.path.exists(VTU_SEAL_PATH):
        try:
            slide.shapes.add_picture(VTU_SEAL_PATH, Inches(0.8), Inches(0.2), Inches(0.75), Inches(0.75))
        except Exception:
            pass

    # SITAR College Logo on Top Right
    if os.path.exists(SITAR_LOGO_PATH):
        try:
            slide.shapes.add_picture(SITAR_LOGO_PATH, Inches(11.78), Inches(0.2), Inches(0.75), Inches(0.75))
        except Exception:
            pass

    # University & Department Banner Box
    univ_box = slide.shapes.add_textbox(Inches(1.7), Inches(0.2), Inches(9.9), Inches(0.75))
    tf_u = univ_box.text_frame
    tf_u.word_wrap = True
    tf_u.margin_left = tf_u.margin_right = tf_u.margin_top = tf_u.margin_bottom = 0
    
    p_u1 = tf_u.paragraphs[0]
    p_u1.text = "VISVESVARAYA TECHNOLOGICAL UNIVERSITY, BELAGAVI"
    p_u1.font.name = FONT_MAIN
    p_u1.font.size = Pt(11)
    p_u1.font.bold = True
    p_u1.font.color.rgb = ACCENT_CYAN
    
    p_u2 = tf_u.add_paragraph()
    p_u2.text = "SAMPOORNA INSTITUTE OF TECHNOLOGY AND RESEARCH  •  DEPT. OF CSE (AI & ML)"
    p_u2.font.name = FONT_MAIN
    p_u2.font.size = Pt(9.5)
    p_u2.font.color.rgb = TEXT_MUTED
    p_u2.space_before = Pt(2)

    # Title Container Card (Glassmorphic obsidian panel)
    add_card(slide, Inches(0.8), Inches(1.05), Inches(11.733), Inches(3.0), bg_color=BG_CARD, border_color=BORDER_CYAN, border_width=1.5)

    # Actual 3D Invest IQ Emblem floating on the right side of the card
    if os.path.exists(LOGO_PATH):
        try:
            slide.shapes.add_picture(LOGO_PATH, Inches(9.85), Inches(1.2), Inches(2.45), Inches(2.45))
        except Exception:
            pass

    # Internal-1 Evaluation Pill Badge
    add_badge(slide, Inches(1.15), Inches(1.25), Inches(4.2), Inches(0.32), 
              "INTERNAL-1 MAJOR PROJECT EVALUATION  •  7TH SEMESTER", BG_CARD_LIGHT, ACCENT_CYAN, font_size=Pt(9))

    # Project Brand Name
    name_box = slide.shapes.add_textbox(Inches(1.15), Inches(1.65), Inches(8.5), Inches(0.75))
    tf_name = name_box.text_frame
    tf_name.word_wrap = True
    tf_name.margin_left = tf_name.margin_right = tf_name.margin_top = tf_name.margin_bottom = 0
    p_name = tf_name.paragraphs[0]
    p_name.text = "INVEST IQ"
    p_name.font.name = FONT_MAIN
    p_name.font.size = Pt(40)
    p_name.font.bold = True
    p_name.font.color.rgb = ACCENT_CYAN

    # Full Academic Project Title
    sub_box = slide.shapes.add_textbox(Inches(1.15), Inches(2.48), Inches(8.5), Inches(1.3))
    tf_sub = sub_box.text_frame
    tf_sub.word_wrap = True
    tf_sub.margin_left = tf_sub.margin_right = tf_sub.margin_top = tf_sub.margin_bottom = 0
    p_sub = tf_sub.paragraphs[0]
    p_sub.text = "An Intelligent Stock Market Prediction System Using Hybrid Machine Learning and Sentiment Analysis for Investment Decision Support"
    p_sub.font.name = FONT_MAIN
    p_sub.font.size = Pt(13)
    p_sub.font.bold = True
    p_sub.font.color.rgb = TEXT_WHITE

    # Bottom Two Equal Cards (Team & Guide Information)
    card_y = Inches(4.25)
    card_h = Inches(2.7)
    card_w = Inches(5.72)

    # Left Card: Project Team
    add_card(slide, Inches(0.8), card_y, card_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)
    
    t_box = slide.shapes.add_textbox(Inches(1.1), card_y + Inches(0.2), card_w - Inches(0.5), card_h - Inches(0.4))
    tf_t = t_box.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_right = tf_t.margin_top = tf_t.margin_bottom = 0

    p_th = tf_t.paragraphs[0]
    p_th.text = "PROJECT TEAM MEMBERS"
    p_th.font.name = FONT_MAIN
    p_th.font.size = Pt(11)
    p_th.font.bold = True
    p_th.font.color.rgb = ACCENT_CYAN

    team_members = [
        ("ABHISHEK PATAROT", "1SZ23CI001"),
        ("MD SALMAN A", "1SZ23CI005"),
        ("PRAJWAL A.N", "1SZ23CI006")
    ]
    for name, usn in team_members:
        p_m = tf_t.add_paragraph()
        p_m.text = f"•  {name}"
        p_m.font.name = FONT_MAIN
        p_m.font.size = Pt(11)
        p_m.font.bold = True
        p_m.font.color.rgb = TEXT_WHITE
        p_m.space_before = Pt(6)

        run_u = p_m.add_run()
        run_u.text = f"  ({usn})"
        run_u.font.bold = False
        run_u.font.color.rgb = ACCENT_TEAL

    p_dept = tf_t.add_paragraph()
    p_dept.text = "BE — Computer Science & Engineering (AIML)"
    p_dept.font.name = FONT_MAIN
    p_dept.font.size = Pt(9.5)
    p_dept.font.color.rgb = TEXT_MUTED
    p_dept.space_before = Pt(8)

    # Right Card: Guide & Institutional Information
    add_card(slide, Inches(6.813), card_y, card_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)
    
    g_box = slide.shapes.add_textbox(Inches(7.113), card_y + Inches(0.2), card_w - Inches(0.5), card_h - Inches(0.4))
    tf_g = g_box.text_frame
    tf_g.word_wrap = True
    tf_g.margin_left = tf_g.margin_right = tf_g.margin_top = tf_g.margin_bottom = 0

    p_gh = tf_g.paragraphs[0]
    p_gh.text = "PROJECT GUIDANCE & INSTITUTION"
    p_gh.font.name = FONT_MAIN
    p_gh.font.size = Pt(11)
    p_gh.font.bold = True
    p_gh.font.color.rgb = ACCENT_TEAL

    p_gn = tf_g.add_paragraph()
    p_gn.text = "Under the Guidance of:"
    p_gn.font.name = FONT_MAIN
    p_gn.font.size = Pt(9.5)
    p_gn.font.color.rgb = TEXT_MUTED
    p_gn.space_before = Pt(6)

    p_gname = tf_g.add_paragraph()
    p_gname.text = "Mrs. BHAVYA B P"
    p_gname.font.name = FONT_MAIN
    p_gname.font.size = Pt(12)
    p_gname.font.bold = True
    p_gname.font.color.rgb = TEXT_WHITE
    p_gname.space_before = Pt(2)

    p_gdesig = tf_g.add_paragraph()
    p_gdesig.text = "Assistant Professor, Dept. of CSE, SITAR"
    p_gdesig.font.name = FONT_MAIN
    p_gdesig.font.size = Pt(10)
    p_gdesig.font.color.rgb = ACCENT_TEAL
    p_gdesig.space_before = Pt(1)

    p_inst = tf_g.add_paragraph()
    p_inst.text = "Sampoorna Institute of Technology and Research"
    p_inst.font.name = FONT_MAIN
    p_inst.font.size = Pt(10.5)
    p_inst.font.bold = True
    p_inst.font.color.rgb = TEXT_WHITE
    p_inst.space_before = Pt(10)

    p_loc = tf_g.add_paragraph()
    p_loc.text = "Channapatna, Ramanagara — 562160  |  Academic Year: 2026–2027"
    p_loc.font.name = FONT_MAIN
    p_loc.font.size = Pt(9)
    p_loc.font.color.rgb = TEXT_MUTED
    p_loc.space_before = Pt(2)


def build_slide_2(prs):
    """SLIDE 2 — AGENDA & PRESENTATION ROADMAP."""
    slide = add_dark_slide(prs)
    add_header(slide, "Table of Contents", "Presentation Roadmap & Agenda", "Structured presentation flow for the Internal-1 major project evaluation")
    add_footer(slide, 2)

    sections = [
        ("01", "Executive Overview & Problem", 
         "Contextual motivation, real-world market non-linearity, and formal academic research problem statement.",
         ["Market Volatility & Non-Linearity", "Engineering Limitations of Isolated Models", "Formal Research Problem Statement"],
         ACCENT_CYAN),

        ("02", "Literature Survey & Baseline Limits", 
         "Comparative review of foundational papers and empirical analysis of existing single-model architectures.",
         ["Nelson et al. (LSTM) & Ariyo et al. (ARIMA)", "Araci (FinBERT) & Lundberg (SHAP)", "Vulnerabilities of Conventional Systems"],
         ACCENT_TEAL),

        ("03", "Proposed System Architecture", 
         "End-to-end multi-tier pipeline integrating real Yahoo Finance market data, 6 models, and explainability.",
         ["Real Market Ingestion & 17 Features", "Hybrid Models: ARIMA, LSTM, Prophet, RF, XGB", "FinBERT Sentiment & SHAP Decision Engine"],
         ACCENT_BLUE),

        ("04", "Requirements & 3-Tier Design", 
         "Hardware/software infrastructure and enterprise 3-tier decoupling for high-throughput AI inference.",
         ["Hardware & CUDA Acceleration Setup", "Next.js 15, FastAPI, PostgreSQL & Redis", "Decoupled Model Service & Data Flow"],
         ACCENT_PURPLE),

        ("05", "Implementation & Empirical Results", 
         "Current milestone progress across 23 components and verified baseline validation metrics on AAPL data.",
         ["23-Component Milestone Status Board", "Empirical RF & XGBoost Class Distributions", "ARIMA Error Metrics & Inference Pipeline"],
         ACCENT_AMBER),

        ("06", "Demonstrable Progress & Next Steps", 
         "Live system artifacts ready for demonstration and clear engineering roadmap for Internal-2.",
         ["Live Swagger UI & Core API Endpoints", "Real Market Data & AAPL Inference Run", "Live Next.js UI & Internal-2 Roadmap"],
         ACCENT_CYAN)
    ]

    cols = 3
    card_w = Inches(3.72)
    card_h = Inches(2.45)
    start_x = Inches(0.8)
    gap_x = Inches(0.28)
    start_y = Inches(1.6)
    gap_y = Inches(0.25)

    for idx, (num, title, desc, bullets, accent) in enumerate(sections):
        r = idx // cols
        c = idx % cols
        cx = start_x + c * (card_w + gap_x)
        cy = start_y + r * (card_h + gap_y)

        add_card(slide, cx, cy, card_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        # Number pill badge
        add_badge(slide, cx + Inches(0.2), cy + Inches(0.18), Inches(0.65), Inches(0.32), num, BG_CARD_LIGHT, accent, font_size=Pt(11))

        # Title
        t_box = slide.shapes.add_textbox(cx + Inches(0.95), cy + Inches(0.14), card_w - Inches(1.1), Inches(0.42))
        tf_t = t_box.text_frame
        tf_t.word_wrap = True
        tf_t.margin_left = tf_t.margin_right = tf_t.margin_top = tf_t.margin_bottom = 0
        p_t = tf_t.paragraphs[0]
        p_t.text = title
        p_t.font.name = FONT_MAIN
        p_t.font.size = Pt(11)
        p_t.font.bold = True
        p_t.font.color.rgb = TEXT_WHITE

        # Description
        d_box = slide.shapes.add_textbox(cx + Inches(0.2), cy + Inches(0.62), card_w - Inches(0.4), Inches(0.55))
        tf_d = d_box.text_frame
        tf_d.word_wrap = True
        tf_d.margin_left = tf_d.margin_right = tf_d.margin_top = tf_d.margin_bottom = 0
        p_d = tf_d.paragraphs[0]
        p_d.text = desc
        p_d.font.name = FONT_MAIN
        p_d.font.size = Pt(8.5)
        p_d.font.color.rgb = TEXT_MUTED

        # Bullet list
        b_box = slide.shapes.add_textbox(cx + Inches(0.2), cy + Inches(1.22), card_w - Inches(0.4), Inches(1.1))
        tf_b = b_box.text_frame
        tf_b.word_wrap = True
        tf_b.margin_left = tf_b.margin_right = tf_b.margin_top = tf_b.margin_bottom = 0
        for b_idx, b_text in enumerate(bullets):
            p = tf_b.paragraphs[0] if b_idx == 0 else tf_b.add_paragraph()
            p.text = f"•  {b_text}"
            p.font.name = FONT_MAIN
            p.font.size = Pt(8)
            p.font.color.rgb = TEXT_PRIMARY
            p.space_before = Pt(2)


def build_slide_3(prs):
    """SLIDE 3 — PROJECT ABSTRACT (With real 3D financial visualization asset card1.png)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Executive Summary", "Project Abstract", "High-level overview of the INVEST IQ architecture, engineering boundaries, and Internal-1 milestone scope")
    add_footer(slide, 3)

    # Left Column: 4 Structured Cards (Width = 6.4 Inches)
    left_w = Inches(6.6)
    cards = [
        ("MARKET VOLATILITY & NON-LINEARITY",
         "Financial stock markets are characterized by extreme stochastic volatility, non-stationary price dynamics, and regime shifts that render conventional static and isolated statistical models fragile across shifting economic cycles.",
         ACCENT_CYAN),

        ("HYBRID MULTI-MODEL ARCHITECTURE",
         "INVEST IQ combines quantitative statistical models (ARIMA), Bayesian time-series (Prophet), deep recurrent neural networks (LSTM), machine learning ensembles (Random Forest, XGBoost), and domain-specific textual sentiment (FinBERT).",
         ACCENT_TEAL),

        ("REAL YAHOO FINANCE MARKET DATA",
         "All market data in INVEST IQ is retrieved live from Yahoo Finance (yfinance). The project explicitly relies on empirical historical OHLCV market data rather than synthetic prices, driving 17 engineered technical indicators.",
         ACCENT_BLUE),

        ("INTERNAL-1 ENGINEERING BOUNDARIES",
         "This evaluation presents work completed to date: active data ingestion pipelines, baseline model validations, core FastAPI backend services, and Next.js frontend scaffolding. Full multi-model consensus and SHAP remain in active progress.",
         ACCENT_AMBER)
    ]

    card_y = Inches(1.6)
    card_h = Inches(1.18)
    gap = Inches(0.12)

    for idx, (title, body, accent) in enumerate(cards):
        cy = card_y + idx * (card_h + gap)
        add_card(slide, Inches(0.8), cy, left_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        box = slide.shapes.add_textbox(Inches(1.0), cy + Inches(0.12), left_w - Inches(0.4), card_h - Inches(0.24))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(10)
        p1.font.bold = True
        p1.font.color.rgb = accent

        p2 = tf.add_paragraph()
        p2.text = body
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(8.5)
        p2.font.color.rgb = TEXT_PRIMARY
        p2.space_before = Pt(3)

    # Right Column: 3D Financial Visualization Showcase (Width = 4.8 Inches)
    right_x = Inches(7.7)
    right_w = Inches(4.833)
    right_h = Inches(5.08)

    # Outer Glass Frame
    add_card(slide, right_x, card_y, right_w, right_h, bg_color=BG_CARD, border_color=BORDER_CYAN, border_width=1.5)

    # Insert 3D Financial Visualization (card1.png)
    if os.path.exists(CARD1_PATH):
        try:
            slide.shapes.add_picture(CARD1_PATH, right_x + Inches(0.15), card_y + Inches(0.15), right_w - Inches(0.3), Inches(3.2))
        except Exception:
            pass

    # Description inside right panel
    cap_box = slide.shapes.add_textbox(right_x + Inches(0.2), card_y + Inches(3.45), right_w - Inches(0.4), Inches(1.45))
    tf_c = cap_box.text_frame
    tf_c.word_wrap = True
    tf_c.margin_left = tf_c.margin_right = tf_c.margin_top = tf_c.margin_bottom = 0

    p_c1 = tf_c.paragraphs[0]
    p_c1.text = "INTELLIGENT HYBRID ANALYTICS ENGINE"
    p_c1.font.name = FONT_MAIN
    p_c1.font.size = Pt(10.5)
    p_c1.font.bold = True
    p_c1.font.color.rgb = ACCENT_CYAN

    p_c2 = tf_c.add_paragraph()
    p_c2.text = "Visual representation of INVEST IQ's real-time financial market analytics workspace: fusing historical price series, holographic multi-timeframe candlestick structures, and machine learning signals into unified investment insights."
    p_c2.font.name = FONT_MAIN
    p_c2.font.size = Pt(8.5)
    p_c2.font.color.rgb = TEXT_MUTED
    p_c2.space_before = Pt(3)


def build_slide_4(prs):
    """SLIDE 4 — INTRODUCTION & MOTIVATION (With real 3D Neural Brain Core asset)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Background & Motivation", "Introduction & Motivation", "Why unified multi-model intelligence and contextual sentiment analysis are required for modern investing")
    add_footer(slide, 4)

    # Top Row: 3 Motivation Cards
    top_y = Inches(1.6)
    card_w = Inches(3.72)
    card_h = Inches(1.75)
    start_x = Inches(0.8)
    gap = Inches(0.28)

    pillars = [
        ("EXTREME MARKET VOLATILITY",
         "Financial stock markets are inherently dynamic, exhibiting sudden price swings, trend shifts, and macro-economic volatility that single-paradigm models fail to anticipate.",
         ACCENT_CYAN),

        ("LIMITS OF ISOLATED MODELS",
         "Stand-alone statistical models (e.g., standard ARIMA) capture linear trends but fail non-linear swings. Stand-alone ML models miss macro-economic news sentiment without textual context.",
         ACCENT_TEAL),

        ("EXPLAINABLE DECISION SUPPORT",
         "Investors require transparent, explainable recommendations rather than black-box probabilities. Attribution via SHAP and confidence-weighted voting empowers disciplined investment decisions.",
         ACCENT_PURPLE)
    ]

    for idx, (title, desc, accent) in enumerate(pillars):
        cx = start_x + idx * (card_w + gap)
        add_card(slide, cx, top_y, card_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        box = slide.shapes.add_textbox(cx + Inches(0.18), top_y + Inches(0.14), card_w - Inches(0.36), card_h - Inches(0.28))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(10.5)
        p1.font.bold = True
        p1.font.color.rgb = accent

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(8.5)
        p2.font.color.rgb = TEXT_PRIMARY
        p2.space_before = Pt(4)

    # Bottom Area: 3D AI Brain Core Showcase + Multi-Stage Pipeline (Height = 3.1 Inches)
    bot_y = Inches(3.55)
    bot_w = Inches(11.733)
    bot_h = Inches(3.1)

    add_card(slide, start_x, bot_y, bot_w, bot_h, bg_color=BG_CARD, border_color=BORDER_CYAN, border_width=1.5)

    # Left: 3D Neural Brain Core Image
    if os.path.exists(BRAIN_3D_PATH):
        try:
            slide.shapes.add_picture(BRAIN_3D_PATH, start_x + Inches(0.2), bot_y + Inches(0.15), Inches(5.6), Inches(2.8))
        except Exception:
            pass

    # Right: Pipeline Architecture Explanation
    right_x = start_x + Inches(6.0)
    right_w = Inches(5.5)

    pipe_box = slide.shapes.add_textbox(right_x, bot_y + Inches(0.18), right_w, Inches(2.75))
    tf_p = pipe_box.text_frame
    tf_p.word_wrap = True
    tf_p.margin_left = tf_p.margin_right = tf_p.margin_top = tf_p.margin_bottom = 0

    p_ph = tf_p.paragraphs[0]
    p_ph.text = "THE INVEST IQ END-TO-END PIPELINE"
    p_ph.font.name = FONT_MAIN
    p_ph.font.size = Pt(11)
    p_ph.font.bold = True
    p_ph.font.color.rgb = ACCENT_CYAN

    pipeline_steps = [
        ("1. Real Market Ingestion", "Automated retrieval of live OHLCV bars via yfinance API connector."),
        ("2. Technical Feature Engineering", "Calculation of 17 indicators (RSI, MACD, ATR, OBV, Moving Averages)."),
        ("3. Multi-Model Parallel Inference", "Statistical (ARIMA, Prophet), Deep Learning (LSTM), and Ensembles (RF, XGBoost)."),
        ("4. Contextual Sentiment Analysis", "FinBERT transformer processing financial news headlines."),
        ("5. Decision Consensus & Explainability", "Confidence-weighted voting ensemble with SHAP feature attribution."),
        ("6. Interactive Web Dashboard", "Next.js frontend delivering live charts, signals, and portfolio intelligence.")
    ]

    for step_title, step_desc in pipeline_steps:
        p = tf_p.add_paragraph()
        p.text = f"•  {step_title}: "
        p.font.name = FONT_MAIN
        p.font.size = Pt(8.5)
        p.font.bold = True
        p.font.color.rgb = ACCENT_TEAL
        p.space_before = Pt(2.5)

        run = p.add_run()
        run.text = step_desc
        run.font.bold = False
        run.font.color.rgb = TEXT_PRIMARY


def build_slide_5(prs):
    """SLIDE 5 — PROBLEM STATEMENT (Split visual: Conventional Limitations vs INVEST IQ Objective)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Research Formulation", "Problem Statement", "Critical limitations of existing trading tools and the engineering objectives of INVEST IQ")
    add_footer(slide, 5)

    col_w = Inches(5.72)
    col_h = Inches(5.08)
    col_y = Inches(1.6)

    # Left Column: Conventional Systems Limitations
    add_card(slide, Inches(0.8), col_y, col_w, col_h, bg_color=BG_CARD, border_color=BORDER_SLATE)
    
    l_box = slide.shapes.add_textbox(Inches(1.05), col_y + Inches(0.32), col_w - Inches(0.5), col_h - Inches(0.48))
    tf_l = l_box.text_frame
    tf_l.word_wrap = True
    tf_l.margin_left = tf_l.margin_right = tf_l.margin_top = tf_l.margin_bottom = 0

    p_lh = tf_l.paragraphs[0]
    p_lh.text = "LIMITATIONS OF CONVENTIONAL SYSTEMS"
    p_lh.font.name = FONT_MAIN
    p_lh.font.size = Pt(11.5)
    p_lh.font.bold = True
    p_lh.font.color.rgb = RGBColor(239, 68, 68)  # Warning Red

    limits = [
        ("Isolated Single-Model Architectures",
         "Most platforms rely exclusively on either technical analysis (lagging indicators) or standalone time-series models (e.g. ARIMA), failing when unexpected structural shifts occur."),
        ("Absence of Market Sentiment Context",
         "Traditional price predictors ignore unstructured financial news, earnings call reports, and market mood, resulting in heavy drawdowns during high-impact news cycles."),
        ("Black-Box Outputs & Lack of Trust",
         "Machine learning models rarely expose feature attributions or explainable reasoning, leaving retail investors unable to verify why an investment signal was generated."),
        ("Fragmented Retail Tooling",
         "Retail investors are forced to switch between disparate platforms for charting, market news, predictive insights, and portfolio tracking, causing operational friction.")
    ]

    for title, desc in limits:
        p = tf_l.add_paragraph()
        p.text = f"✕  {title}"
        p.font.name = FONT_MAIN
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = RGBColor(252, 165, 165)
        p.space_before = Pt(8)

        p_b = tf_l.add_paragraph()
        p_b.text = desc
        p_b.font.name = FONT_MAIN
        p_b.font.size = Pt(8.5)
        p_b.font.color.rgb = TEXT_PRIMARY
        p_b.space_before = Pt(2)

    # Right Column: The INVEST IQ Objective + 3D Shield Asset
    add_card(slide, Inches(6.813), col_y, col_w, col_h, bg_color=BG_CARD, border_color=BORDER_CYAN, border_width=1.5)
    
    r_box = slide.shapes.add_textbox(Inches(7.063), col_y + Inches(0.32), col_w - Inches(0.5), Inches(2.65))
    tf_r = r_box.text_frame
    tf_r.word_wrap = True
    tf_r.margin_left = tf_r.margin_right = tf_r.margin_top = tf_r.margin_bottom = 0

    p_rh = tf_r.paragraphs[0]
    p_rh.text = "THE INVEST IQ ENGINEERING OBJECTIVE"
    p_rh.font.name = FONT_MAIN
    p_rh.font.size = Pt(11.5)
    p_rh.font.bold = True
    p_rh.font.color.rgb = ACCENT_CYAN

    objectives = [
        ("Multi-Model Hybrid Ensemble", "Deploy ARIMA, Prophet, LSTM, Random Forest, and XGBoost in parallel to balance linear, non-linear, and ensemble predictive capabilities."),
        ("Domain-Specific Sentiment Context", "Integrate FinBERT transformer fine-tuned on financial corpora to extract granular polarity from live financial headlines."),
        ("Transparent Explainability (SHAP)", "Provide SHAP feature importance attributions and confidence-adjusted voting so every BUY/SELL signal is fully interpretable."),
        ("Unified Cyber-Fintech Platform", "Deliver an end-to-end web system connecting real yfinance market data, FastAPI backend, and Next.js frontend.")
    ]

    for title, desc in objectives:
        p = tf_r.add_paragraph()
        p.text = f"✓  {title}"
        p.font.name = FONT_MAIN
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = ACCENT_TEAL
        p.space_before = Pt(4)

        p_b = tf_r.add_paragraph()
        p_b.text = desc
        p_b.font.name = FONT_MAIN
        p_b.font.size = Pt(8.5)
        p_b.font.color.rgb = TEXT_PRIMARY
        p_b.space_before = Pt(1.5)

    # Insert 3D Shield (Explainable AI / Confidence / Risk) inside bottom of right column
    if os.path.exists(SHIELD_3D_PATH):
        try:
            slide.shapes.add_picture(SHIELD_3D_PATH, Inches(7.063), col_y + Inches(3.05), col_w - Inches(0.5), Inches(1.85))
        except Exception:
            pass


def build_slide_6(prs):
    """SLIDE 6 — LITERATURE SURVEY (Comparative academic matrix with subtle highlighting)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Academic Foundation", "Literature Survey", "Comparative analysis of foundational research papers informing the INVEST IQ multi-model architecture")
    add_footer(slide, 6)

    table_card = add_card(slide, Inches(0.8), Inches(1.6), Inches(11.733), Inches(5.08), bg_color=BG_CARD, border_color=BORDER_SLATE)

    rows = 6
    cols = 4
    left = Inches(0.95)
    top = Inches(1.75)
    width = Inches(11.433)
    height = Inches(4.78)

    table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table

    table.columns[0].width = Inches(2.2)
    table.columns[1].width = Inches(3.2)
    table.columns[2].width = Inches(3.2)
    table.columns[3].width = Inches(2.833)

    headers = ["Author & Paper", "Methodology / Technique", "Key Contribution", "Identified Limitation"]
    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = BG_CARD_LIGHT
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.font.name = FONT_MAIN
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = ACCENT_CYAN

    papers = [
        ("Nelson et al. (2017)\nExpert Systems with Applications",
         "Long Short-Term Memory (LSTM) recurrent neural networks on 15-minute intraday equity data.",
         "Demonstrated superiority of recurrent deep architectures over standard MLPs in capturing temporal dependencies.",
         "Excludes qualitative news sentiment; computationally expensive during regime shifts."),

        ("Ariyo et al. (2014)\nIEEE Int. Conf. on Electronics",
         "Autoregressive Integrated Moving Average (ARIMA) models for linear stock forecasting.",
         "Established solid mathematical benchmark for linear price trend prediction and baseline autoregression.",
         "Assumes linearity and stationary errors; struggles with volatile financial shocks."),

        ("Araci (2019)\nFinBERT: Financial Sentiment Analysis",
         "Fine-tuning BERT on financial news and disclosure corpora (Financial PhraseBank).",
         "Significantly outperformed general-purpose NLP models (VADER, Loughran-McDonald) on financial polarity.",
         "Evaluates textual sentiment in isolation; lacks integration with quantitative price charts."),

        ("Lundberg & Lee (2017)\nAdvances in Neural Information (NeurIPS)",
         "A Unified Approach to Interpreting Model Predictions (SHAP values based on game theory).",
         "Provides mathematically consistent, local and global feature attribution for complex ensembles.",
         "High computational overhead when computing exact Shapley values on large real-time feature sets."),

        ("Taylor & Letham (2018)\nThe American Statistician",
         "Prophet: Forecasting at Scale (Bayesian generalized additive model with decomposable components).",
         "Robust handling of non-linear trends, multiple seasonality cycles, holiday effects, and missing data.",
         "Assumes continuous trends; prone to lag when rapid intraday market reversals occur.")
    ]

    for r_idx, (author, method, contrib, limit) in enumerate(papers, start=1):
        bg_col = BG_CARD if r_idx % 2 == 1 else BG_CARD_ALT
        data = [author, method, contrib, limit]
        for c_idx, val in enumerate(data):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_col
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.text_frame.margin_left = Inches(0.08)
            cell.text_frame.margin_right = Inches(0.08)
            cell.text_frame.margin_top = Inches(0.05)
            cell.text_frame.margin_bottom = Inches(0.05)
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_MAIN
            p.font.size = Pt(8.5)
            if c_idx == 0:
                p.font.bold = True
                p.font.color.rgb = TEXT_WHITE
            elif c_idx == 1:
                p.font.color.rgb = ACCENT_TEAL
            elif c_idx == 2:
                p.font.color.rgb = TEXT_PRIMARY
            else:
                p.font.color.rgb = RGBColor(252, 165, 165)


def build_slide_7(prs):
    """SLIDE 7 — EXISTING SYSTEM & LIMITATIONS."""
    slide = add_dark_slide(prs)
    add_header(slide, "Comparative Baseline", "Existing System & Limitations", "Architectural flow of conventional stock prediction systems and their engineering limitations")
    add_footer(slide, 7)

    # Top Area: Conventional Flow Diagram (Glass panel)
    top_y = Inches(1.6)
    top_h = Inches(1.9)
    add_card(slide, Inches(0.8), top_y, Inches(11.733), top_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

    hdr_box = slide.shapes.add_textbox(Inches(1.0), top_y + Inches(0.12), Inches(11.3), Inches(0.3))
    tf_h = hdr_box.text_frame
    p_h = tf_h.paragraphs[0]
    p_h.text = "CONVENTIONAL SYSTEM ARCHITECTURAL PIPELINE (SINGLE-MODEL / ISOLATED)"
    p_h.font.name = FONT_MAIN
    p_h.font.size = Pt(10.5)
    p_h.font.bold = True
    p_h.font.color.rgb = ACCENT_AMBER

    # Flow Steps
    steps = [
        ("Historical Raw Data", "Static CSV / Daily Price", RGBColor(100, 116, 139)),
        ("Basic Preprocessing", "Simple Log Returns / MinMax", RGBColor(100, 116, 139)),
        ("Standalone Model", "Single ARIMA or Basic LSTM", RGBColor(185, 28, 28)),
        ("Point Estimate Output", "Raw Price Number (No Bounds)", RGBColor(185, 28, 28)),
        ("Manual Trade Decision", "Unassisted / Black-Box", RGBColor(100, 116, 139))
    ]

    card_w = Inches(2.0)
    card_h = Inches(0.95)
    gap = Inches(0.35)
    start_x = Inches(1.05)
    sy = top_y + Inches(0.65)

    for idx, (title, sub, border_col) in enumerate(steps):
        cx = start_x + idx * (card_w + gap)
        add_card(slide, cx, sy, card_w, card_h, bg_color=BG_CARD_LIGHT, border_color=border_col)

        b = slide.shapes.add_textbox(cx + Inches(0.08), sy + Inches(0.12), card_w - Inches(0.16), card_h - Inches(0.24))
        tf = b.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p1 = tf.paragraphs[0]
        p1.text = title
        p1.alignment = PP_ALIGN.CENTER
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(9.5)
        p1.font.bold = True
        p1.font.color.rgb = TEXT_WHITE

        p2 = tf.add_paragraph()
        p2.text = sub
        p2.alignment = PP_ALIGN.CENTER
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(8)
        p2.font.color.rgb = TEXT_MUTED
        p2.space_before = Pt(2)

        # Draw connector arrow
        if idx < len(steps) - 1:
            ax = cx + card_w + Inches(0.06)
            arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, ax, sy + Inches(0.35), Inches(0.22), Inches(0.18))
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = ACCENT_AMBER
            arrow.line.color.rgb = ACCENT_AMBER

    # Bottom Area: 4 Critical Engineering Limitations
    bot_y = Inches(3.7)
    bot_h = Inches(2.98)
    card_w2 = Inches(2.78)
    gap2 = Inches(0.2)

    critiques = [
        ("Vulnerability to Regime Shifts",
         "Single models assume uniform underlying price distribution. When interest rates, earnings surprises, or black-swan macro events occur, isolated models suffer from catastrophic error propagation.",
         RGBColor(239, 68, 68)),

        ("Complete Blindness to Sentiment",
         "Financial stock prices react instantly to news headlines, Fed statements, and earnings calls. Conventional systems possess zero NLP capability to parse unstructured textual disclosures.",
         RGBColor(245, 158, 11)),

        ("Lack of Uncertainty Bounds",
         "Outputs are typically single price points without confidence intervals or probabilistic calibration. Investors cannot assess whether an indicator has 51% or 95% directional confidence.",
         RGBColor(239, 68, 68)),

        ("Opaque Black-Box Reasoning",
         "Neural architectures fail to disclose which market features (RSI, moving average, trading volume) influenced the output, making regulatory compliance and investor trust impossible.",
         RGBColor(245, 158, 11))
    ]

    for idx, (title, desc, accent) in enumerate(critiques):
        cx = Inches(0.8) + idx * (card_w2 + gap2)
        add_card(slide, cx, bot_y, card_w2, bot_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        box = slide.shapes.add_textbox(cx + Inches(0.15), bot_y + Inches(0.18), card_w2 - Inches(0.3), bot_h - Inches(0.36))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(10)
        p1.font.bold = True
        p1.font.color.rgb = accent

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(8.5)
        p2.font.color.rgb = TEXT_PRIMARY
        p2.space_before = Pt(4)


def build_slide_8(prs):
    """SLIDE 8 — PROPOSED SYSTEM ARCHITECTURE (Hero showcase with 3D AI Brain Core)."""
    slide = add_dark_slide(prs)
    add_header(slide, "System Architecture", "Proposed System Architecture", "End-to-end multi-model pipeline fusing live yfinance market data, 6 models, and SHAP explainability")
    add_footer(slide, 8)

    # 5 Architectural Flow Layers
    layers = [
        ("LAYER 1: REAL MARKET DATA INGESTION",
         "Automated ingestion of live OHLCV bars via Yahoo Finance (yfinance) API. Validated on AAPL and major equities.",
         STATUS_GREEN_BG, STATUS_GREEN_TXT, "VERIFIED"),

        ("LAYER 2: FEATURE ENGINEERING (17 INDICATORS)",
         "Calculates ATR-14, RSI-14, MACD, MACD Signal, OBV, SMA-20, EMA-26, ROC-12, and volatility bands.",
         STATUS_GREEN_BG, STATUS_GREEN_TXT, "VERIFIED"),

        ("LAYER 3: MULTI-MODEL PARALLEL PIPELINE",
         "Parallel inference: ARIMA (RMSE 15.26), Prophet, PyTorch LSTM, Scikit-learn Random Forest, and XGBoost.",
         STATUS_GREEN_BG, STATUS_GREEN_TXT, "BASELINE VERIFIED"),

        ("LAYER 4: FINBERT SENTIMENT ANALYSIS",
         "Domain-specific transformer processing financial news headlines to yield positive/neutral/negative polarities.",
         STATUS_AMBER_BG, STATUS_AMBER_TXT, "IN PROGRESS"),

        ("LAYER 5: DECISION ENGINE & SHAP EXPLAINABILITY",
         "Confidence-weighted ensemble voting with SHAP attribution explaining top predictive feature contributions.",
         STATUS_BLUE_BG, STATUS_BLUE_TXT, "PLANNED / PHASE-2")
    ]

    left_w = Inches(6.8)
    card_y = Inches(1.6)
    card_h = Inches(0.92)
    gap = Inches(0.12)

    for idx, (title, desc, s_bg, s_txt, s_label) in enumerate(layers):
        cy = card_y + idx * (card_h + gap)
        add_card(slide, Inches(0.8), cy, left_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        # Status badge
        add_badge(slide, Inches(1.0), cy + Inches(0.12), Inches(1.5), Inches(0.24), s_label, s_bg, s_txt, font_size=Pt(7.5))

        # Title
        t_box = slide.shapes.add_textbox(Inches(2.6), cy + Inches(0.08), left_w - Inches(2.7), Inches(0.28))
        tf_t = t_box.text_frame
        tf_t.word_wrap = True
        tf_t.margin_left = tf_t.margin_right = tf_t.margin_top = tf_t.margin_bottom = 0
        p_t = tf_t.paragraphs[0]
        p_t.text = title
        p_t.font.name = FONT_MAIN
        p_t.font.size = Pt(9.5)
        p_t.font.bold = True
        p_t.font.color.rgb = TEXT_WHITE

        # Description
        d_box = slide.shapes.add_textbox(Inches(1.0), cy + Inches(0.42), left_w - Inches(1.2), Inches(0.45))
        tf_d = d_box.text_frame
        tf_d.word_wrap = True
        tf_d.margin_left = tf_d.margin_right = tf_d.margin_top = tf_d.margin_bottom = 0
        p_d = tf_d.paragraphs[0]
        p_d.text = desc
        p_d.font.name = FONT_MAIN
        p_d.font.size = Pt(8.5)
        p_d.font.color.rgb = TEXT_MUTED

    # Right Column: 3D AI Brain Core Visual Showcase (Width = 4.6 Inches)
    right_x = Inches(7.9)
    right_w = Inches(4.633)
    right_h = Inches(5.08)

    add_card(slide, right_x, card_y, right_w, right_h, bg_color=BG_CARD, border_color=BORDER_CYAN, border_width=1.5)

    # Insert 3D Neural Brain Core Image
    if os.path.exists(BRAIN_3D_PATH):
        try:
            slide.shapes.add_picture(BRAIN_3D_PATH, right_x + Inches(0.15), card_y + Inches(0.15), right_w - Inches(0.3), Inches(2.8))
        except Exception:
            pass

    # Description inside right panel
    cap_box = slide.shapes.add_textbox(right_x + Inches(0.2), card_y + Inches(3.05), right_w - Inches(0.4), Inches(1.9))
    tf_c = cap_box.text_frame
    tf_c.word_wrap = True
    tf_c.margin_left = tf_c.margin_right = tf_c.margin_top = tf_c.margin_bottom = 0

    p_c1 = tf_c.paragraphs[0]
    p_c1.text = "6-MODEL HYBRID AI ARCHITECTURE"
    p_c1.font.name = FONT_MAIN
    p_c1.font.size = Pt(10.5)
    p_c1.font.bold = True
    p_c1.font.color.rgb = ACCENT_CYAN

    p_c2 = tf_c.add_paragraph()
    p_c2.text = "Statistical (ARIMA, Prophet), Deep Learning (LSTM), Machine Learning Ensembles (RF, XGBoost), and NLP (FinBERT) coordinated through a confidence-weighted decision matrix. Status: Baseline quantitative models verified; FinBERT & SHAP integration in progress."
    p_c2.font.name = FONT_MAIN
    p_c2.font.size = Pt(8.5)
    p_c2.font.color.rgb = TEXT_PRIMARY
    p_c2.space_before = Pt(3)


def build_slide_9(prs):
    """SLIDE 9 — SYSTEM REQUIREMENTS (HARDWARE & SOFTWARE)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Engineering Specifications", "System Requirements", "Hardware infrastructure and software technology stack configured for development and evaluation")
    add_footer(slide, 9)

    col_w = Inches(5.72)
    col_h = Inches(5.08)
    col_y = Inches(1.6)

    # Left Column: Hardware Requirements
    add_card(slide, Inches(0.8), col_y, col_w, col_h, bg_color=BG_CARD, border_color=BORDER_SLATE)
    
    h_box = slide.shapes.add_textbox(Inches(1.05), col_y + Inches(0.18), col_w - Inches(0.5), col_h - Inches(0.36))
    tf_h = h_box.text_frame
    tf_h.word_wrap = True
    tf_h.margin_left = tf_h.margin_right = tf_h.margin_top = tf_h.margin_bottom = 0

    p_hh = tf_h.paragraphs[0]
    p_hh.text = "HARDWARE SPECIFICATIONS (TRAINING & INFERENCE)"
    p_hh.font.name = FONT_MAIN
    p_hh.font.size = Pt(11.5)
    p_hh.font.bold = True
    p_hh.font.color.rgb = ACCENT_CYAN

    hw_specs = [
        ("Processor / CPU", "Intel Core i7 / AMD Ryzen 7 (8+ cores, 16 threads, 3.2+ GHz) for parallel technical indicator computation and multi-process model evaluation."),
        ("System Memory (RAM)", "16 GB minimum (32 GB recommended) for in-memory rolling feature matrices and concurrent time-series parameter optimization."),
        ("GPU Acceleration", "NVIDIA GeForce RTX 3060 / 4060 (6–12 GB VRAM) with CUDA 12.x / cuDNN acceleration for PyTorch LSTM backpropagation and FinBERT transformer tokenization."),
        ("Storage Subsystem", "512 GB NVMe SSD (minimum 2500 MB/s read throughput) for PostgreSQL transaction logs, Parquet cache, and serialized model checkpoints."),
        ("Network Connectivity", "High-speed broadband (minimum 25 Mbps) for continuous Yahoo Finance market data polling and financial news scraping.")
    ]

    for title, desc in hw_specs:
        p = tf_h.add_paragraph()
        p.text = f"•  {title}: "
        p.font.name = FONT_MAIN
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = ACCENT_TEAL
        p.space_before = Pt(6)

        run = p.add_run()
        run.text = desc
        run.font.bold = False
        run.font.color.rgb = TEXT_PRIMARY

    # Right Column: Software Specifications
    add_card(slide, Inches(6.813), col_y, col_w, col_h, bg_color=BG_CARD, border_color=BORDER_SLATE)
    
    s_box = slide.shapes.add_textbox(Inches(7.063), col_y + Inches(0.18), col_w - Inches(0.5), col_h - Inches(0.36))
    tf_s = s_box.text_frame
    tf_s.word_wrap = True
    tf_s.margin_left = tf_s.margin_right = tf_s.margin_top = tf_s.margin_bottom = 0

    p_sh = tf_s.paragraphs[0]
    p_sh.text = "SOFTWARE SPECIFICATIONS & RUNTIMES"
    p_sh.font.name = FONT_MAIN
    p_sh.font.size = Pt(11.5)
    p_sh.font.bold = True
    p_sh.font.color.rgb = ACCENT_TEAL

    sw_specs = [
        ("Backend Framework", "Python 3.11  •  FastAPI 0.115+  •  Uvicorn ASGI  •  Pydantic v2"),
        ("Frontend Application", "Next.js 15 (App Router)  •  React 19  •  TypeScript  •  Tailwind CSS"),
        ("Database & Caching", "PostgreSQL 16 (Relational Engine)  •  Redis 7 (In-Memory Cache)"),
        ("Machine Learning", "PyTorch 2.4  •  Scikit-learn  •  XGBoost  •  Prophet  •  Statsmodels"),
        ("Financial NLP & Explainability", "Hugging Face Transformers (ProsusAI/finbert)  •  SHAP Explainer"),
        ("Market Data Ingestion", "yfinance API connector (Real historical & delayed equity bars)"),
        ("DevOps & Tooling", "Docker  •  Docker Compose  •  Git  •  Pytest  •  Vitest")
    ]

    for title, desc in sw_specs:
        p = tf_s.add_paragraph()
        p.text = f"•  {title}"
        p.font.name = FONT_MAIN
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = ACCENT_CYAN
        p.space_before = Pt(6)

        p_b = tf_s.add_paragraph()
        p_b.text = desc
        p_b.font.name = FONT_MAIN
        p_b.font.size = Pt(8.5)
        p_b.font.color.rgb = TEXT_PRIMARY
        p_b.space_before = Pt(1.5)


def build_slide_10(prs):
    """SLIDE 10 — SYSTEM ARCHITECTURE & 3-TIER WORKING."""
    slide = add_dark_slide(prs)
    add_header(slide, "Technical Blueprint", "System Architecture & Working", "Decoupled 3-tier enterprise architecture ensuring scalable data ingestion and model inference")
    add_footer(slide, 10)

    card_w = Inches(3.72)
    col_w = card_w
    col_h = Inches(5.08)
    start_x = Inches(0.8)
    gap = Inches(0.28)
    top_y = Inches(1.6)

    tiers = [
        ("TIER 1: CLIENT & PRESENTATION",
         "NEXT.JS 15 FRONTEND",
         "Delivers real-time interactive user interface, TradingView candlestick charts, stock search autocomplete, and portfolio transaction management.",
         [
             "Next.js 15 App Router & React 19",
             "Tailwind CSS Dark Obsidian UI Theme",
             "Dynamic TradingView Candlestick Visualizer",
             "Portfolio Summary & Transaction Dialogue",
             "Status: Scaffolding & Live Market View VERIFIED"
         ],
         ACCENT_CYAN),

        ("TIER 2: CORE APPLICATION & DATA",
         "FASTAPI & POSTGRESQL / REDIS",
         "Coordinates authentication, portfolio state, real-time yfinance market ingestion, and caching layers with sub-50ms latency.",
         [
             "FastAPI Async REST Endpoints & Pydantic v2",
             "yfinance Connector (OHLCV Market Data)",
             "PostgreSQL 16 Relational Storage Engine",
             "Redis 7 Sub-Millisecond Caching Layer",
             "Status: Operational Backend & Routes VERIFIED"
         ],
         ACCENT_TEAL),

        ("TIER 3: AI INFERENCE & DECISION",
         "HYBRID ML / FINBERT / SHAP",
         "Executes 6 models in parallel, calculates 17 technical indicators, evaluates sentiment polarity, and generates confidence-weighted consensus.",
         [
             "Feature Pipeline: ATR, RSI, MACD, OBV (VERIFIED)",
             "ARIMA & Prophet Time-Series Forecasts (VERIFIED)",
             "Random Forest & XGBoost Ensembles (VERIFIED)",
             "FinBERT Transformer Sentiment (IN PROGRESS)",
             "SHAP Explainability & Weighted Voting (PLANNED)"
         ],
         ACCENT_PURPLE)
    ]

    for idx, (tag, title, desc, bullets, accent) in enumerate(tiers):
        cx = start_x + idx * (card_w + gap)
        add_card(slide, cx, top_y, card_w, col_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        # Header tag
        add_badge(slide, cx + Inches(0.2), top_y + Inches(0.18), card_w - Inches(0.4), Inches(0.28), tag, BG_CARD_LIGHT, accent, font_size=Pt(8))

        # Title
        t_box = slide.shapes.add_textbox(cx + Inches(0.2), top_y + Inches(0.55), card_w - Inches(0.4), Inches(0.35))
        tf_t = t_box.text_frame
        tf_t.word_wrap = True
        tf_t.margin_left = tf_t.margin_right = tf_t.margin_top = tf_t.margin_bottom = 0
        p_t = tf_t.paragraphs[0]
        p_t.text = title
        p_t.alignment = PP_ALIGN.CENTER
        p_t.font.name = FONT_MAIN
        p_t.font.size = Pt(11)
        p_t.font.bold = True
        p_t.font.color.rgb = TEXT_WHITE

        # Description
        d_box = slide.shapes.add_textbox(cx + Inches(0.2), top_y + Inches(0.95), card_w - Inches(0.4), Inches(0.75))
        tf_d = d_box.text_frame
        tf_d.word_wrap = True
        tf_d.margin_left = tf_d.margin_right = tf_d.margin_top = tf_d.margin_bottom = 0
        p_d = tf_d.paragraphs[0]
        p_d.text = desc
        p_d.font.name = FONT_MAIN
        p_d.font.size = Pt(8.5)
        p_d.font.color.rgb = TEXT_MUTED

        # Bullet list
        b_box = slide.shapes.add_textbox(cx + Inches(0.2), top_y + Inches(1.8), card_w - Inches(0.4), Inches(3.0))
        tf_b = b_box.text_frame
        tf_b.word_wrap = True
        tf_b.margin_left = tf_b.margin_right = tf_b.margin_top = tf_b.margin_bottom = 0
        for b_idx, b_text in enumerate(bullets):
            p = tf_b.paragraphs[0] if b_idx == 0 else tf_b.add_paragraph()
            p.text = f"•  {b_text}"
            p.font.name = FONT_MAIN
            p.font.size = Pt(8.5)
            p.font.color.rgb = TEXT_PRIMARY
            p.space_before = Pt(6)


def build_slide_11(prs):
    """SLIDE 11 — IMPLEMENTATION STATUS DASHBOARD (23 components across platform & AI)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Milestone Tracking", "Implementation Status", "Verified status of the 23 key engineering components across platform infrastructure and AI models")
    add_footer(slide, 11)

    col_w = Inches(5.72)
    col_h = Inches(5.08)
    col_y = Inches(1.6)

    # Left Column: Core Platform & Infrastructure (11 items)
    add_card(slide, Inches(0.8), col_y, col_w, col_h, bg_color=BG_CARD, border_color=BORDER_SLATE)
    
    l_box = slide.shapes.add_textbox(Inches(1.0), col_y + Inches(0.12), col_w - Inches(0.4), Inches(0.35))
    tf_l = l_box.text_frame
    p_lh = tf_l.paragraphs[0]
    p_lh.text = "CORE PLATFORM & INFRASTRUCTURE MODULES"
    p_lh.font.name = FONT_MAIN
    p_lh.font.size = Pt(11)
    p_lh.font.bold = True
    p_lh.font.color.rgb = ACCENT_CYAN

    platform_items = [
        ("FastAPI Application Core & Router Scaffolding", "VERIFIED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("Yahoo Finance (yfinance) Live Ingestion Connector", "VERIFIED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("PostgreSQL Database Schema & Migration Setup", "VERIFIED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("Redis Caching Layer for Market Quotes", "CONFIGURED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("JWT Authentication & Token Handling Services", "IMPLEMENTED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("Portfolio Holdings & Transaction Management API", "IMPLEMENTED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("Interactive OpenAPI Swagger Documentation (/docs)", "VERIFIED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("Next.js 15 Web Application Layout & Dark UI", "VERIFIED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("Interactive TradingView Candlestick Chart UI", "VERIFIED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("WebSocket Real-Time Notification Scaffolding", "IN PROGRESS", STATUS_AMBER_BG, STATUS_AMBER_TXT),
        ("Docker Containerization & Multi-Service Compose", "CONFIGURED", STATUS_GREEN_BG, STATUS_GREEN_TXT)
    ]

    item_y = col_y + Inches(0.44)
    item_h = Inches(0.33)
    gap = Inches(0.04)

    for idx, (name, status, s_bg, s_txt) in enumerate(platform_items):
        iy = item_y + idx * (item_h + gap)
        add_card(slide, Inches(1.0), iy, col_w - Inches(0.4), item_h, bg_color=BG_CARD_LIGHT, border_color=None)

        tb = slide.shapes.add_textbox(Inches(1.1), iy + Inches(0.03), Inches(3.6), Inches(0.27))
        tf = tb.text_frame
        tf.word_wrap = False
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = name
        p.font.name = FONT_MAIN
        p.font.size = Pt(8.5)
        p.font.color.rgb = TEXT_PRIMARY

        add_badge(slide, Inches(4.85), iy + Inches(0.04), Inches(1.45), Inches(0.25), status, s_bg, s_txt, font_size=Pt(7.5))

    # Right Column: AI / ML & Decision Pipeline (12 items)
    add_card(slide, Inches(6.813), col_y, col_w, col_h, bg_color=BG_CARD, border_color=BORDER_SLATE)
    
    r_box = slide.shapes.add_textbox(Inches(7.013), col_y + Inches(0.12), col_w - Inches(0.4), Inches(0.35))
    tf_r = r_box.text_frame
    p_rh = tf_r.paragraphs[0]
    p_rh.text = "AI / ML & DECISION PIPELINE MODULES"
    p_rh.font.name = FONT_MAIN
    p_rh.font.size = Pt(11)
    p_rh.font.bold = True
    p_rh.font.color.rgb = ACCENT_TEAL

    ai_items = [
        ("OHLCV Data Preprocessing & Alignment Pipeline", "VERIFIED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("17 Technical Indicators Computation Engine", "VERIFIED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("Random Forest Directional Classifier (Historical AAPL)", "VERIFIED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("XGBoost Directional Classifier (Historical AAPL)", "VERIFIED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("ARIMA(5,1,0) Time-Series Baseline (Historical AAPL)", "VERIFIED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("Prophet Trend & Seasonality Decomposition Model", "VERIFIED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("PyTorch LSTM Deep Recurrent Neural Network", "VERIFIED", STATUS_GREEN_BG, STATUS_GREEN_TXT),
        ("FinBERT Transformer Sentiment Integration", "IN PROGRESS", STATUS_AMBER_BG, STATUS_AMBER_TXT),
        ("Automated Financial News Headline Scraper", "IN PROGRESS", STATUS_AMBER_BG, STATUS_AMBER_TXT),
        ("Confidence-Weighted Multi-Model Voting Ensemble", "IN PROGRESS", STATUS_AMBER_BG, STATUS_AMBER_TXT),
        ("SHAP Explainability & Feature Attribution Engine", "PLANNED", STATUS_BLUE_BG, STATUS_BLUE_TXT),
        ("Risk-Adjusted Portfolio Optimization (Phase-2)", "PLANNED", STATUS_BLUE_BG, STATUS_BLUE_TXT)
    ]

    for idx, (name, status, s_bg, s_txt) in enumerate(ai_items):
        iy = item_y + idx * (item_h + gap)
        add_card(slide, Inches(7.013), iy, col_w - Inches(0.4), item_h, bg_color=BG_CARD_LIGHT, border_color=None)

        tb = slide.shapes.add_textbox(Inches(7.113), iy + Inches(0.03), Inches(3.6), Inches(0.27))
        tf = tb.text_frame
        tf.word_wrap = False
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = name
        p.font.name = FONT_MAIN
        p.font.size = Pt(8.5)
        p.font.color.rgb = TEXT_PRIMARY

        add_badge(slide, Inches(10.85), iy + Inches(0.04), Inches(1.45), Inches(0.25), status, s_bg, s_txt, font_size=Pt(7.5))


def build_slide_12(prs):
    """SLIDE 12 — TECHNOLOGY STACK."""
    slide = add_dark_slide(prs)
    add_header(slide, "Engineering Tooling", "Technology Stack", "Modern, high-performance technology ecosystem powering INVEST IQ")
    add_footer(slide, 12)

    categories = [
        ("FRONTEND ECOSYSTEM",
         "Next.js 15, React 19, TypeScript, Tailwind CSS, Lucide Icons, TradingView Lightweight Charts",
         ["Next.js 15 App Router Architecture", "Tailwind CSS Obsidian & Neon Theme", "TypeScript Type-Safe API Client", "Interactive Financial Candlestick Charts"],
         ACCENT_CYAN),

        ("BACKEND ARCHITECTURE",
         "FastAPI, Python 3.11, Uvicorn ASGI, Pydantic v2, SQLAlchemy, AsyncPG, python-jose",
         ["Asynchronous High-Throughput REST APIs", "Pydantic v2 Strict Request Validation", "Decoupled Service-Layer Architecture", "OpenAPI Specification & Auto-Generated Docs"],
         ACCENT_TEAL),

        ("DATA & PERSISTENCE",
         "PostgreSQL 16, Redis 7 In-Memory Cache, yfinance Market Ingestion, Parquet Storage",
         ["PostgreSQL Relational Portfolios & Users", "Redis Sub-Millisecond Quote Caching", "Real Yahoo Finance Historical OHLCV Bars", "Columnar Parquet Feature Storage"],
         ACCENT_BLUE),

        ("AI & MACHINE LEARNING",
         "PyTorch 2.4, Hugging Face (FinBERT), Scikit-learn, XGBoost, Prophet, Statsmodels (ARIMA), SHAP",
         ["PyTorch Deep LSTM Recurrent Networks", "Hugging Face FinBERT Financial Sentiment", "XGBoost & Random Forest Ensembles", "SHAP Game-Theoretic Feature Explainer"],
         ACCENT_PURPLE),

        ("DEVOPS & TESTING",
         "Docker, Docker Compose, Git / GitHub, Pytest, Vitest, Ruff Linter, Pre-Commit",
         ["Multi-Container Docker Environment", "Automated Pytest Backend Unit Suites", "Vitest React Frontend Component Testing", "CI/CD Ready Monorepo Workflow"],
         ACCENT_AMBER),

        ("SECURITY & PROTOCOLS",
         "Stateless JWT Bearer Tokens, Bcrypt Hashing, CORS Whitelisting, Pydantic Schema Guards",
         ["Stateless JWT Bearer Token Security", "Bcrypt 12-Round Password Hashing", "Strict CORS Origin Whitelisting", "Pydantic Request Sanitation & Guards"],
         ACCENT_CYAN)
    ]

    cols = 3
    card_w = Inches(3.72)
    card_h = Inches(2.45)
    start_x = Inches(0.8)
    gap_x = Inches(0.28)
    start_y = Inches(1.6)
    gap_y = Inches(0.25)

    for idx, (title, stack, bullets, accent) in enumerate(categories):
        r = idx // cols
        c = idx % cols
        cx = start_x + c * (card_w + gap_x)
        cy = start_y + r * (card_h + gap_y)

        add_card(slide, cx, cy, card_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        # Title
        t_box = slide.shapes.add_textbox(cx + Inches(0.18), cy + Inches(0.14), card_w - Inches(0.36), Inches(0.35))
        tf_t = t_box.text_frame
        tf_t.word_wrap = True
        tf_t.margin_left = tf_t.margin_right = tf_t.margin_top = tf_t.margin_bottom = 0
        p_t = tf_t.paragraphs[0]
        p_t.text = title
        p_t.font.name = FONT_MAIN
        p_t.font.size = Pt(11)
        p_t.font.bold = True
        p_t.font.color.rgb = accent

        # Stack summary
        s_box = slide.shapes.add_textbox(cx + Inches(0.18), cy + Inches(0.48), card_w - Inches(0.36), Inches(0.55))
        tf_s = s_box.text_frame
        tf_s.word_wrap = True
        tf_s.margin_left = tf_s.margin_right = tf_s.margin_top = tf_s.margin_bottom = 0
        p_s = tf_s.paragraphs[0]
        p_s.text = stack
        p_s.font.name = FONT_MAIN
        p_s.font.size = Pt(8.5)
        p_s.font.bold = True
        p_s.font.color.rgb = TEXT_WHITE

        # Bullets
        b_box = slide.shapes.add_textbox(cx + Inches(0.18), cy + Inches(1.1), card_w - Inches(0.36), Inches(1.25))
        tf_b = b_box.text_frame
        tf_b.word_wrap = True
        tf_b.margin_left = tf_b.margin_right = tf_b.margin_top = tf_b.margin_bottom = 0
        for b_idx, b_text in enumerate(bullets):
            p = tf_b.paragraphs[0] if b_idx == 0 else tf_b.add_paragraph()
            p.text = f"•  {b_text}"
            p.font.name = FONT_MAIN
            p.font.size = Pt(8)
            p.font.color.rgb = TEXT_MUTED
            p.space_before = Pt(2)


def build_slide_13(prs):
    """SLIDE 13 — TEST CASES & QUALITY ASSURANCE."""
    slide = add_dark_slide(prs)
    add_header(slide, "Verification & Quality", "Test Cases & QA Matrix", "Empirical test suite results verifying data ingestion, feature generation, and API stability")
    add_footer(slide, 13)

    table_card = add_card(slide, Inches(0.8), Inches(1.6), Inches(11.733), Inches(5.08), bg_color=BG_CARD, border_color=BORDER_SLATE)

    rows = 9
    cols = 5
    left = Inches(0.95)
    top = Inches(1.75)
    width = Inches(11.433)
    height = Inches(4.78)

    table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table

    table.columns[0].width = Inches(0.9)
    table.columns[1].width = Inches(2.8)
    table.columns[2].width = Inches(3.4)
    table.columns[3].width = Inches(2.8)
    table.columns[4].width = Inches(1.533)

    headers = ["TC-ID", "Test Module / Feature", "Input / Condition", "Expected & Observed Result", "Status"]
    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = BG_CARD_LIGHT
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.font.name = FONT_MAIN
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = ACCENT_CYAN

    test_cases = [
        ("TC-01", "Yahoo Finance Ingestion", "Query AAPL live daily OHLCV bars via yfinance API connector.", "Returns valid OHLCV DataFrame with 0 missing timestamps.", "PASS / VERIFIED"),
        ("TC-02", "Feature Engineering", "Compute 17 technical indicators on 276 historical bars.", "ATR, RSI, MACD, OBV, and SMAs generated without NaN leakage.", "PASS / VERIFIED"),
        ("TC-03", "Random Forest Classifier", "Train/eval RF on 76 supervised samples (60/16 split).", "Outputs probability distribution (42.77% UP, 57.23% DOWN).", "PASS / VERIFIED"),
        ("TC-04", "XGBoost Classifier", "Evaluate XGBoost on AAPL historical feature matrix.", "Produces directional signal: UP (61.46% UP, 38.54% DOWN).", "PASS / VERIFIED"),
        ("TC-05", "ARIMA Time-Series", "Fit ARIMA(5,1,0) on AAPL historical closing price series.", "Converges with empirical metrics: RMSE 15.2611, MAE 12.1423.", "PASS / VERIFIED"),
        ("TC-06", "FastAPI Core & Routes", "GET /health, /ready, /docs, /api/v1/instruments.", "HTTP 200 OK across core endpoints; OpenAPI schema validated.", "PASS / VERIFIED"),
        ("TC-07", "Next.js UI & Candlestick", "Render /markets/AAPL in browser with live candles.", "Interactive TradingView candlestick chart renders accurately.", "PASS / VERIFIED"),
        ("TC-08", "FinBERT Sentiment Flow", "Process financial news headlines for AAPL ticker.", "FinBERT pipeline initialized; live news ingestion validation in progress.", "IN PROGRESS")
    ]

    for r_idx, (t_id, mod, cond, res, stat) in enumerate(test_cases, start=1):
        bg_col = BG_CARD if r_idx % 2 == 1 else BG_CARD_ALT
        data = [t_id, mod, cond, res, stat]
        for c_idx, val in enumerate(data):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_col
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.text_frame.margin_left = Inches(0.08)
            cell.text_frame.margin_right = Inches(0.08)
            cell.text_frame.margin_top = Inches(0.04)
            cell.text_frame.margin_bottom = Inches(0.04)
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_MAIN
            p.font.size = Pt(8.5)
            if c_idx == 0:
                p.font.bold = True
                p.font.color.rgb = ACCENT_CYAN
            elif c_idx == 4:
                p.font.bold = True
                p.font.color.rgb = STATUS_GREEN_TXT if "PASS" in val else STATUS_AMBER_TXT
            else:
                p.font.color.rgb = TEXT_PRIMARY


def build_slide_14(prs):
    """SLIDE 14 — EMPIRICAL MODEL VALIDATION (With real 3D Pie & Bar Chart asset)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Experimental Evaluation", "Model Validation & Baseline Results", "Empirical performance numbers from historical AAPL model experiments and inference verification")
    add_footer(slide, 14)

    # 4 Structured Result Cards on Left
    left_w = Inches(6.8)
    card_y = Inches(1.6)
    card_h = Inches(1.15)
    gap = Inches(0.12)

    results = [
        ("RANDOM FOREST DIRECTIONAL CLASSIFIER (AAPL)",
         "Evaluated on historical AAPL dataset. Class distribution: 42.77% UP  |  57.23% DOWN. (Earlier baseline run: 64.40% UP, 35.60% DOWN). Demonstrates balanced split under varying historical regimes.",
         ACCENT_CYAN),

        ("XGBOOST CLASSIFIER & TRAINING EXPERIMENT",
         "XGBoost evaluation: 61.46% UP  |  38.54% DOWN (Signal: UP). Training experiment: 276 OHLCV bars, 17 engineered features, 76 supervised samples (60 train / 16 test), yielding 43.75% validation directional accuracy.",
         ACCENT_TEAL),

        ("ARIMA(5,1,0) TIME-SERIES BENCHMARK (AAPL)",
         "Evaluated on real historical AAPL closing price series. Empirical error metrics: RMSE = 15.2611  |  MAE = 12.1423. Serves as linear statistical reference for the non-linear deep learning models.",
         ACCENT_PURPLE),

        ("CURRENT INFERENCE ENGINE RUN (AAPL)",
         "Inference pipeline loaded: LSTM, ARIMA, Prophet, Random Forest, XGBoost. Real AAPL run produced BUY verdict with approx 55.43% confidence. CRITICAL NOTE: FinBERT was excluded because news items = 0.",
         ACCENT_AMBER)
    ]

    for idx, (title, desc, accent) in enumerate(results):
        cy = card_y + idx * (card_h + gap)
        add_card(slide, Inches(0.8), cy, left_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        box = slide.shapes.add_textbox(Inches(1.0), cy + Inches(0.1), left_w - Inches(0.4), card_h - Inches(0.2))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(9.5)
        p1.font.bold = True
        p1.font.color.rgb = accent

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(8.5)
        p2.font.color.rgb = TEXT_PRIMARY
        p2.space_before = Pt(3)

    # Right Column: 3D Visualization of Model Class Distribution (Width = 4.6 Inches)
    right_x = Inches(7.9)
    right_w = Inches(4.633)
    right_h = Inches(5.08)

    add_card(slide, right_x, card_y, right_w, right_h, bg_color=BG_CARD, border_color=BORDER_CYAN, border_width=1.5)

    # Insert 3D Pie & Bar Chart Image
    if os.path.exists(PIE_3D_PATH):
        try:
            slide.shapes.add_picture(PIE_3D_PATH, right_x + Inches(0.15), card_y + Inches(0.15), right_w - Inches(0.3), Inches(2.75))
        except Exception:
            pass

    # Prominent Academic Footnote & Clarification
    cap_box = slide.shapes.add_textbox(right_x + Inches(0.2), card_y + Inches(3.05), right_w - Inches(0.4), Inches(1.9))
    tf_c = cap_box.text_frame
    tf_c.word_wrap = True
    tf_c.margin_left = tf_c.margin_right = tf_c.margin_top = tf_c.margin_bottom = 0

    p_c1 = tf_c.paragraphs[0]
    p_c1.text = "EMPIRICAL EVALUATION INTEGRITY"
    p_c1.font.name = FONT_MAIN
    p_c1.font.size = Pt(10)
    p_c1.font.bold = True
    p_c1.font.color.rgb = ACCENT_AMBER

    p_c2 = tf_c.add_paragraph()
    p_c2.text = "All reported metrics reflect specific baseline experimental runs on historical AAPL equity data. The 43.75% directional accuracy and 15.2611 RMSE represent initial single-fold evaluation windows, NOT overall system accuracy. Full multi-fold walk-forward cross-validation is scheduled for Phase-2."
    p_c2.font.name = FONT_MAIN
    p_c2.font.size = Pt(8)
    p_c2.font.color.rgb = TEXT_MUTED
    p_c2.space_before = Pt(3)


def build_slide_15(prs):
    """SLIDE 15 — CURRENT DEMONSTRABLE PROGRESS (ACTUAL SCREENSHOTS, ZERO PLACEHOLDERS)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Project Deliverables", "Current Demonstrable Progress", "Operational system modules verified and ready for live demonstration during Internal-1 evaluation")
    add_footer(slide, 15)

    # 3 Large Screenshot Panels (Width = 3.72 Inches, Height = 5.08 Inches)
    demos = [
        ("GET /docs  •  OpenAPI v3.1",
         SCREEN_SWAGGER,
         "FASTAPI CORE API — SWAGGER UI",
         "Operational FastAPI backend with active API routes (/health, /api/v1/instruments, /api/v1/auth) and interactive OpenAPI documentation at http://localhost:8000/docs.",
         ACCENT_CYAN),

        ("GET /api/v1/ai/predict/AAPL",
         SCREEN_AAPL_PRED,
         "REAL MARKET DATA + INFERENCE RUN",
         "Live inference engine response on real AAPL data: base price $305.26, predicted price $313.18, 55.43% confidence, BUY verdict. Member models: LSTM, ARIMA, Prophet, RF, XGB.",
         ACCENT_TEAL),

        ("HTTP://LOCALHOST:3000/MARKETS/AAPL",
         SCREEN_NEXTJS_UI,
         "INVEST IQ WEB UI — LIVE CANDLESTICK",
         "Next.js 15 web application connected to project backend: live AAPL quote ($305.26) and interactive TradingView candlestick chart rendered from real yfinance market bars.",
         ACCENT_PURPLE)
    ]

    card_w = Inches(3.72)
    card_h = Inches(5.08)
    start_x = Inches(0.8)
    gap = Inches(0.28)
    top_y = Inches(1.6)

    for idx, (tag, img_path, title, desc, accent) in enumerate(demos):
        cx = start_x + idx * (card_w + gap)
        add_card(slide, cx, top_y, card_w, card_h, bg_color=BG_CARD, border_color=accent, border_width=1.5)

        # Header tag
        add_badge(slide, cx + Inches(0.18), top_y + Inches(0.14), card_w - Inches(0.36), Inches(0.26), tag, BG_CARD_LIGHT, accent, font_size=Pt(8))

        # Viewport with actual screenshot
        vp_y = top_y + Inches(0.48)
        vp_w = card_w - Inches(0.36)
        vp_h = Inches(2.85)

        if os.path.exists(img_path):
            try:
                slide.shapes.add_picture(img_path, cx + Inches(0.18), vp_y, vp_w, vp_h)
            except Exception:
                pass

        # Caption Title
        cap_y = vp_y + vp_h + Inches(0.12)
        t_box = slide.shapes.add_textbox(cx + Inches(0.18), cap_y, card_w - Inches(0.36), Inches(0.35))
        tf_t = t_box.text_frame
        tf_t.word_wrap = True
        tf_t.margin_left = tf_t.margin_right = tf_t.margin_top = tf_t.margin_bottom = 0
        p_t = tf_t.paragraphs[0]
        p_t.text = title
        p_t.font.name = FONT_MAIN
        p_t.font.size = Pt(9.5)
        p_t.font.bold = True
        p_t.font.color.rgb = TEXT_WHITE

        # Caption Description
        d_box = slide.shapes.add_textbox(cx + Inches(0.18), cap_y + Inches(0.35), card_w - Inches(0.36), Inches(1.15))
        tf_d = d_box.text_frame
        tf_d.word_wrap = True
        tf_d.margin_left = tf_d.margin_right = tf_d.margin_top = tf_d.margin_bottom = 0
        p_d = tf_d.paragraphs[0]
        p_d.text = desc
        p_d.font.name = FONT_MAIN
        p_d.font.size = Pt(8)
        p_d.font.color.rgb = TEXT_MUTED
        p_d.space_before = Pt(2)


def build_slide_16(prs):
    """SLIDE 16 — CONCLUSION & FUTURE WORK ROADMAP."""
    slide = add_dark_slide(prs)
    add_header(slide, "Summary & Outlook", "Conclusion & Future Work", "Summary of completed Internal-1 achievements and structured roadmap leading to the final semester project")
    add_footer(slide, 16)

    card_w = Inches(3.72)
    col_w = card_w
    col_h = Inches(5.08)
    start_x = Inches(0.8)
    gap = Inches(0.28)
    top_y = Inches(1.6)

    phases = [
        ("PHASE 1: INTERNAL-1 EVALUATION",
         "WORK COMPLETED (CURRENT STATE)",
         "Foundational engineering completed: end-to-end architecture defined, real Yahoo Finance market ingestion active, 17 technical indicators calculated, baseline models operational, FastAPI backend active, and Next.js frontend verified.",
         [
             "Real Market Ingestion & Preprocessing",
             "17 Technical Indicators Computation",
             "Baseline ML (RF, XGBoost, ARIMA, Prophet)",
             "FastAPI Async Backend & /docs Routes",
             "Next.js 15 Web Application & Candlestick UI",
             "Docker Environment & Local Database"
         ],
         STATUS_GREEN_TXT, STATUS_GREEN_BG, "CURRENT STATUS: VERIFIED"),

        ("PHASE 2: INTERNAL-2 MILESTONES",
         "INTEGRATION & CALIBRATION",
         "Active focus areas: complete FinBERT sentiment transformer integration with automated news crawlers, implement SHAP explainability attribution, and calibrate confidence-adjusted multi-model voting weights.",
         [
             "FinBERT Financial Sentiment Fine-Tuning",
             "Automated News & Disclosure Scraping",
             "SHAP Local & Global Feature Attribution",
             "Confidence-Adjusted Voting Ensemble",
             "Portfolio Recommendation Engine",
             "End-to-End WebSocket Push Alerts"
         ],
         STATUS_AMBER_TXT, STATUS_AMBER_BG, "TARGET: INTERNAL-2"),

        ("PHASE 3: FINAL SEMESTER DEFENSE",
         "SYSTEM HARDENING & DEPLOYMENT",
         "Final project deliverables: multi-asset backtesting across 5+ years of historical market regimes, automated risk analytics, production deployment with CI/CD pipelines, and comprehensive academic dissertation.",
         [
             "Multi-Asset Walk-Forward Backtesting",
             "Automated Risk Metrics (Sharpe, Drawdown)",
             "Cloud Deployment & Load Balancing",
             "Comprehensive Benchmarking vs Baselines",
             "User Acceptance Testing & Performance QA",
             "Final Project Dissertation & Defense"
         ],
         STATUS_BLUE_TXT, STATUS_BLUE_BG, "TARGET: FINAL EXAM")
    ]

    for idx, (tag, title, desc, bullets, s_txt, s_bg, s_lbl) in enumerate(phases):
        cx = start_x + idx * (card_w + gap)
        add_card(slide, cx, top_y, card_w, col_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        # Status badge
        add_badge(slide, cx + Inches(0.2), top_y + Inches(0.18), card_w - Inches(0.4), Inches(0.28), s_lbl, s_bg, s_txt, font_size=Pt(8))

        # Title
        t_box = slide.shapes.add_textbox(cx + Inches(0.2), top_y + Inches(0.55), card_w - Inches(0.4), Inches(0.35))
        tf_t = t_box.text_frame
        tf_t.word_wrap = True
        tf_t.margin_left = tf_t.margin_right = tf_t.margin_top = tf_t.margin_bottom = 0
        p_t = tf_t.paragraphs[0]
        p_t.text = title
        p_t.alignment = PP_ALIGN.CENTER
        p_t.font.name = FONT_MAIN
        p_t.font.size = Pt(10.5)
        p_t.font.bold = True
        p_t.font.color.rgb = TEXT_WHITE

        # Description
        d_box = slide.shapes.add_textbox(cx + Inches(0.2), top_y + Inches(0.95), card_w - Inches(0.4), Inches(0.75))
        tf_d = d_box.text_frame
        tf_d.word_wrap = True
        tf_d.margin_left = tf_d.margin_right = tf_d.margin_top = tf_d.margin_bottom = 0
        p_d = tf_d.paragraphs[0]
        p_d.text = desc
        p_d.font.name = FONT_MAIN
        p_d.font.size = Pt(8.5)
        p_d.font.color.rgb = TEXT_MUTED

        # Bullet list
        b_box = slide.shapes.add_textbox(cx + Inches(0.2), top_y + Inches(1.8), card_w - Inches(0.4), Inches(3.0))
        tf_b = b_box.text_frame
        tf_b.word_wrap = True
        tf_b.margin_left = tf_b.margin_right = tf_b.margin_top = tf_b.margin_bottom = 0
        for b_idx, b_text in enumerate(bullets):
            p = tf_b.paragraphs[0] if b_idx == 0 else tf_b.add_paragraph()
            p.text = f"•  {b_text}"
            p.font.name = FONT_MAIN
            p.font.size = Pt(8.5)
            p.font.color.rgb = TEXT_PRIMARY
            p.space_before = Pt(6)


def build_slide_17(prs):
    """SLIDE 17 — THANK YOU / CLOSING (Majestic centerpiece with actual 3D Invest IQ emblem)."""
    slide = add_dark_slide(prs)

    # 1. Background Cinematic Banner Elements across center
    if os.path.exists(BANNER_PATH):
        try:
            slide.shapes.add_picture(BANNER_PATH, Inches(0.8), Inches(1.0), Inches(11.733), Inches(5.5))
        except Exception:
            pass

    # Translucent obsidian glass panel
    panel = add_card(slide, Inches(1.5), Inches(0.8), Inches(10.333), Inches(5.9), bg_color=BG_OBSIDIAN, border_color=BORDER_CYAN, border_width=1.5)

    # Actual 3D Invest IQ Emblem as the Hero Centerpiece
    if os.path.exists(LOGO_PATH):
        try:
            slide.shapes.add_picture(LOGO_PATH, Inches(5.666), Inches(1.15), Inches(2.0), Inches(2.0))
        except Exception:
            pass

    # Large "THANK YOU" Heading
    t_box = slide.shapes.add_textbox(Inches(2.0), Inches(3.25), Inches(9.333), Inches(0.8))
    tf_t = t_box.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_right = tf_t.margin_top = tf_t.margin_bottom = 0
    p_t = tf_t.paragraphs[0]
    p_t.text = "THANK YOU"
    p_t.alignment = PP_ALIGN.CENTER
    p_t.font.name = FONT_MAIN
    p_t.font.size = Pt(40)
    p_t.font.bold = True
    p_t.font.color.rgb = ACCENT_CYAN

    # Project Title Subtitle
    sub_box = slide.shapes.add_textbox(Inches(2.0), Inches(4.1), Inches(9.333), Inches(0.6))
    tf_sub = sub_box.text_frame
    tf_sub.word_wrap = True
    tf_sub.margin_left = tf_sub.margin_right = tf_sub.margin_top = tf_sub.margin_bottom = 0
    p_sub = tf_sub.paragraphs[0]
    p_sub.text = "INVEST IQ: An Intelligent Stock Market Prediction System Using Hybrid Machine Learning and Sentiment Analysis for Investment Decision Support"
    p_sub.alignment = PP_ALIGN.CENTER
    p_sub.font.name = FONT_MAIN
    p_sub.font.size = Pt(11)
    p_sub.font.bold = True
    p_sub.font.color.rgb = TEXT_WHITE

    # Project Team, Guide, and University Line
    info_box = slide.shapes.add_textbox(Inches(2.0), Inches(4.85), Inches(9.333), Inches(1.5))
    tf_i = info_box.text_frame
    tf_i.word_wrap = True
    tf_i.margin_left = tf_i.margin_right = tf_i.margin_top = tf_i.margin_bottom = 0

    p_team = tf_i.paragraphs[0]
    p_team.text = "Project Team: Abhishek Patarot (1SZ23CI001)  •  MD Salman A (1SZ23CI005)  •  Prajwal A.N (1SZ23CI006)"
    p_team.alignment = PP_ALIGN.CENTER
    p_team.font.name = FONT_MAIN
    p_team.font.size = Pt(10)
    p_team.font.bold = True
    p_team.font.color.rgb = ACCENT_TEAL

    p_guide = tf_i.add_paragraph()
    p_guide.text = "Under the Guidance of: Mrs. Bhavya B P, Assistant Professor, Dept. of CSE"
    p_guide.alignment = PP_ALIGN.CENTER
    p_guide.font.name = FONT_MAIN
    p_guide.font.size = Pt(9.5)
    p_guide.font.color.rgb = TEXT_PRIMARY
    p_guide.space_before = Pt(3)

    p_inst = tf_i.add_paragraph()
    p_inst.text = "Sampoorna Institute of Technology and Research  •  Visvesvaraya Technological University (VTU)"
    p_inst.alignment = PP_ALIGN.CENTER
    p_inst.font.name = FONT_MAIN
    p_inst.font.size = Pt(9.5)
    p_inst.font.color.rgb = TEXT_MUTED
    p_inst.space_before = Pt(2)

    p_qa = tf_i.add_paragraph()
    p_qa.text = "Questions & Discussion"
    p_qa.alignment = PP_ALIGN.CENTER
    p_qa.font.name = FONT_MAIN
    p_qa.font.size = Pt(12)
    p_qa.font.bold = True
    p_qa.font.color.rgb = ACCENT_CYAN
    p_qa.space_before = Pt(8)


# ==========================================
# MAIN EXECUTION
# ==========================================

def main():
    prs = create_base_presentation()

    print("Building Slide 1: Cover Page...")
    build_slide_1(prs)

    print("Building Slide 2: Agenda & Presentation Roadmap...")
    build_slide_2(prs)

    print("Building Slide 3: Project Abstract...")
    build_slide_3(prs)

    print("Building Slide 4: Introduction & Motivation...")
    build_slide_4(prs)

    print("Building Slide 5: Problem Statement...")
    build_slide_5(prs)

    print("Building Slide 6: Literature Survey...")
    build_slide_6(prs)

    print("Building Slide 7: Existing System & Limitations...")
    build_slide_7(prs)

    print("Building Slide 8: Proposed System Architecture...")
    build_slide_8(prs)

    print("Building Slide 9: System Requirements...")
    build_slide_9(prs)

    print("Building Slide 10: System Architecture & 3-Tier Working...")
    build_slide_10(prs)

    print("Building Slide 11: Implementation Status Dashboard...")
    build_slide_11(prs)

    print("Building Slide 12: Technology Stack...")
    build_slide_12(prs)

    print("Building Slide 13: Test Cases & Quality Assurance...")
    build_slide_13(prs)

    print("Building Slide 14: Model Validation & Empirical Results...")
    build_slide_14(prs)

    print("Building Slide 15: Current Demonstrable Progress (Actual Screenshots)...")
    build_slide_15(prs)

    print("Building Slide 16: Conclusion & Future Work Roadmap...")
    build_slide_16(prs)

    print("Building Slide 17: Thank You / Closing...")
    build_slide_17(prs)

    output_path = os.path.join(ROOT, "INVEST_IQ_Internal_1_Presentation.pptx")
    prs.save(output_path)
    print(f"\n[SUCCESS] Presentation saved to: {output_path}")
    print(f"Total slides: {len(prs.slides)}")


if __name__ == "__main__":
    main()
