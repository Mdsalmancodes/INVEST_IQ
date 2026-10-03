"""
INVEST IQ - VTU Major Project Presentation Generator
Redesigned into a Simple, Professional, Academic Presentation for College / VTU Viva.

Main Goal: Make the teacher/examiner understand the project easily in 30 seconds per slide.
Follows the exact 18-slide academic structure:
 1. Title Page
 2. Table of Contents
 3. Abstract
 4. Introduction
 5. Problem Statement
 6. Literature Survey (from official INVEST IQ synopsis)
 7. Existing System
 8. Proposed System
 9. Requirements Specification
10. Methodology / Working
11. System Architecture
12. Working of the Models
13. Decision Engine + SHAP
14. Test Cases / Testing
15. Results / Output (Actual INVEST IQ Screenshots)
16. Conclusion
17. Future Scope
18. Thank You / Questions
"""

import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# ==========================================
# PALETTE DEFINITIONS (VTU Academic Dark Theme)
# ==========================================
BG_OBSIDIAN = RGBColor(4, 9, 18)        # Clean Dark Navy #040912
BG_CARD = RGBColor(11, 20, 36)          # Elevated Panel Navy #0B1424
BG_CARD_LIGHT = RGBColor(18, 30, 52)    # Highlight Card #121E34
BG_CARD_ALT = RGBColor(8, 15, 28)       # Deep Card #080F1C

BORDER_SLATE = RGBColor(30, 48, 76)     # Subtle Border #1E304C
BORDER_CYAN = RGBColor(0, 240, 255)     # Glowing Cyan #00F0FF
BORDER_TEAL = RGBColor(0, 229, 190)     # Mint Teal #00E5BE

ACCENT_CYAN = RGBColor(0, 240, 255)     # Electric Cyan #00F0FF
ACCENT_TEAL = RGBColor(0, 229, 190)     # Mint Teal #00E5BE
ACCENT_BLUE = RGBColor(56, 189, 248)    # Sky Blue #38BDF8
ACCENT_AMBER = RGBColor(245, 158, 11)   # Amber Alert #F59E0B
ACCENT_RED = RGBColor(239, 68, 68)      # Bearish Red #EF4444

TEXT_WHITE = RGBColor(255, 255, 255)    # Pure White #FFFFFF
TEXT_PRIMARY = RGBColor(226, 232, 240)  # Primary Off-White #E2E8F0
TEXT_MUTED = RGBColor(148, 163, 184)    # Slate Gray #94A3B8
TEXT_DIM = RGBColor(100, 116, 139)      # Dim Slate #64748B

STATUS_GREEN_BG = RGBColor(6, 78, 59)
STATUS_GREEN_TXT = RGBColor(52, 211, 153)

FONT_MAIN = "Segoe UI"

ROOT = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(ROOT, "apps", "web", "public", "invest-iq-logo.png")
VTU_SEAL_PATH = os.path.join(ROOT, "downloads", "extracted_docx", "word", "media", "image1.png")
SITAR_LOGO_PATH = os.path.join(ROOT, "downloads", "extracted_docx", "word", "media", "image2.jpeg")

SCREEN_SWAGGER = os.path.join(ROOT, "scratch", "slide15_swagger.png")
SCREEN_AAPL_PRED = os.path.join(ROOT, "scratch", "slide15_aapl_prediction.png")
SCREEN_NEXTJS_UI = os.path.join(ROOT, "scratch", "slide15_nextjs_ui.png")
SCREEN_NEXTJS_FULL = os.path.join(ROOT, "scratch", "nextjs_screenshot.png")


# ==========================================
# SLIDE BUILDER HELPER FUNCTIONS
# ==========================================

def create_base_presentation():
    """Initializes 16:9 widescreen presentation."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def add_dark_slide(prs):
    """Adds a slide with solid dark navy background."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG_OBSIDIAN
    bg.line.color.rgb = BG_OBSIDIAN
    bg.line.width = Pt(0)
    return slide


def add_header(slide, category_tag, title_text, subtitle_text=None, show_mini_logo=True):
    """Creates a clean, consistent academic header across content slides."""
    # Top Category Tag
    tag_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.38), Inches(10.5), Inches(0.28))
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
    title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.66), Inches(10.5), Inches(0.52))
    tf_title = title_box.text_frame
    tf_title.word_wrap = True
    tf_title.margin_left = tf_title.margin_right = tf_title.margin_top = tf_title.margin_bottom = 0
    p_title = tf_title.paragraphs[0]
    p_title.text = title_text
    p_title.font.name = FONT_MAIN
    p_title.font.size = Pt(21)
    p_title.font.bold = True
    p_title.font.color.rgb = TEXT_WHITE

    # Cyan Accent Underline
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.22), Inches(2.2), Inches(0.03))
    line.fill.solid()
    line.fill.fore_color.rgb = ACCENT_CYAN
    line.line.color.rgb = ACCENT_CYAN

    # Optional Subtitle
    if subtitle_text:
        sub_box = slide.shapes.add_textbox(Inches(3.2), Inches(1.13), Inches(8.5), Inches(0.32))
        tf_sub = sub_box.text_frame
        tf_sub.word_wrap = True
        tf_sub.margin_left = tf_sub.margin_right = tf_sub.margin_top = tf_sub.margin_bottom = 0
        p_sub = tf_sub.paragraphs[0]
        p_sub.text = subtitle_text
        p_sub.font.name = FONT_MAIN
        p_sub.font.size = Pt(10.5)
        p_sub.font.color.rgb = TEXT_MUTED

    # Real Mini Invest IQ Emblem in top-right corner
    if show_mini_logo and os.path.exists(LOGO_PATH):
        try:
            slide.shapes.add_picture(LOGO_PATH, Inches(12.1), Inches(0.35), Inches(0.75), Inches(0.75))
        except Exception:
            pass


def add_footer(slide, slide_num, total_slides=18):
    """Creates a clean bottom footer with academic details."""
    div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(6.92), Inches(11.733), Inches(0.015))
    div.fill.solid()
    div.fill.fore_color.rgb = BORDER_SLATE
    div.line.color.rgb = BORDER_SLATE

    # Footer Left
    left_box = slide.shapes.add_textbox(Inches(0.8), Inches(6.98), Inches(6.0), Inches(0.28))
    tf_l = left_box.text_frame
    tf_l.word_wrap = True
    tf_l.margin_left = tf_l.margin_right = tf_l.margin_top = tf_l.margin_bottom = 0
    p_l = tf_l.paragraphs[0]
    p_l.text = "INVEST IQ — Intelligent Stock Market Prediction & Decision Support System"
    p_l.font.name = FONT_MAIN
    p_l.font.size = Pt(8.5)
    p_l.font.color.rgb = TEXT_MUTED

    # Footer Center
    mid_box = slide.shapes.add_textbox(Inches(6.8), Inches(6.98), Inches(3.8), Inches(0.28))
    tf_m = mid_box.text_frame
    tf_m.word_wrap = True
    tf_m.margin_left = tf_m.margin_right = tf_m.margin_top = tf_m.margin_bottom = 0
    p_m = tf_m.paragraphs[0]
    p_m.alignment = PP_ALIGN.CENTER
    p_m.text = "Dept. of AIML | SITAR Channapatna | VTU"
    p_m.font.name = FONT_MAIN
    p_m.font.size = Pt(8.5)
    p_m.font.color.rgb = TEXT_MUTED

    # Footer Right
    right_box = slide.shapes.add_textbox(Inches(10.733), Inches(6.98), Inches(1.8), Inches(0.28))
    tf_r = right_box.text_frame
    tf_r.word_wrap = True
    tf_r.margin_left = tf_r.margin_right = tf_r.margin_top = tf_r.margin_bottom = 0
    p_r = tf_r.paragraphs[0]
    p_r.alignment = PP_ALIGN.RIGHT
    p_r.text = f"Slide {slide_num} of {total_slides}"
    p_r.font.name = FONT_MAIN
    p_r.font.size = Pt(8.5)
    p_r.font.bold = True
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


def add_badge(slide, left, top, width, height, text, bg_color, text_color, font_size=Pt(8.5)):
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
# SLIDE BUILDERS (1 to 18)
# ==========================================

def build_slide_1(prs):
    """SLIDE 1 — TITLE PAGE (Academic VTU format)."""
    slide = add_dark_slide(prs)

    # Top Cyan Line
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.06))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = ACCENT_CYAN
    top_bar.line.color.rgb = ACCENT_CYAN

    # VTU Seal on Top Left
    if os.path.exists(VTU_SEAL_PATH):
        try:
            slide.shapes.add_picture(VTU_SEAL_PATH, Inches(0.8), Inches(0.25), Inches(0.85), Inches(0.85))
        except Exception:
            pass

    # SITAR College Logo on Top Right
    if os.path.exists(SITAR_LOGO_PATH):
        try:
            slide.shapes.add_picture(SITAR_LOGO_PATH, Inches(11.68), Inches(0.25), Inches(0.85), Inches(0.85))
        except Exception:
            pass

    # University & College Header
    univ_box = slide.shapes.add_textbox(Inches(1.8), Inches(0.22), Inches(9.7), Inches(0.85))
    tf_u = univ_box.text_frame
    tf_u.word_wrap = True
    tf_u.margin_left = tf_u.margin_right = tf_u.margin_top = tf_u.margin_bottom = 0
    
    p_u1 = tf_u.paragraphs[0]
    p_u1.alignment = PP_ALIGN.CENTER
    p_u1.text = "VISVESVARAYA TECHNOLOGICAL UNIVERSITY, BELAGAVI"
    p_u1.font.name = FONT_MAIN
    p_u1.font.size = Pt(11.5)
    p_u1.font.bold = True
    p_u1.font.color.rgb = ACCENT_CYAN
    
    p_u2 = tf_u.add_paragraph()
    p_u2.alignment = PP_ALIGN.CENTER
    p_u2.text = "SAMPOORNA INSTITUTE OF TECHNOLOGY AND RESEARCH, CHANNAPATNA"
    p_u2.font.name = FONT_MAIN
    p_u2.font.size = Pt(10)
    p_u2.font.bold = True
    p_u2.font.color.rgb = TEXT_WHITE
    p_u2.space_before = Pt(2)

    p_u3 = tf_u.add_paragraph()
    p_u3.alignment = PP_ALIGN.CENTER
    p_u3.text = "DEPARTMENT OF ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING"
    p_u3.font.name = FONT_MAIN
    p_u3.font.size = Pt(9.5)
    p_u3.font.color.rgb = ACCENT_TEAL
    p_u3.space_before = Pt(2)

    # Title Container Card
    add_card(slide, Inches(0.8), Inches(1.28), Inches(11.733), Inches(2.95), bg_color=BG_CARD, border_color=BORDER_SLATE, border_width=1)

    # Logo on right of title card
    if os.path.exists(LOGO_PATH):
        try:
            slide.shapes.add_picture(LOGO_PATH, Inches(10.1), Inches(1.5), Inches(2.2), Inches(2.2))
        except Exception:
            pass

    # Presentation Badge
    add_badge(slide, Inches(1.15), Inches(1.48), Inches(3.6), Inches(0.28), 
              "FINAL YEAR MAJOR PROJECT PRESENTATION", BG_CARD_LIGHT, ACCENT_CYAN, font_size=Pt(8.5))

    # Project Title
    name_box = slide.shapes.add_textbox(Inches(1.15), Inches(1.85), Inches(8.8), Inches(0.7))
    tf_name = name_box.text_frame
    tf_name.word_wrap = True
    tf_name.margin_left = tf_name.margin_right = tf_name.margin_top = tf_name.margin_bottom = 0
    p_name = tf_name.paragraphs[0]
    p_name.text = "INVEST IQ"
    p_name.font.name = FONT_MAIN
    p_name.font.size = Pt(36)
    p_name.font.bold = True
    p_name.font.color.rgb = ACCENT_CYAN

    # Subtitle
    sub_box = slide.shapes.add_textbox(Inches(1.15), Inches(2.6), Inches(8.8), Inches(1.2))
    tf_sub = sub_box.text_frame
    tf_sub.word_wrap = True
    tf_sub.margin_left = tf_sub.margin_right = tf_sub.margin_top = tf_sub.margin_bottom = 0
    p_sub = tf_sub.paragraphs[0]
    p_sub.text = "An Intelligent Stock Market Prediction System Using Hybrid Machine Learning and Sentiment Analysis for Investment Decision Support"
    p_sub.font.name = FONT_MAIN
    p_sub.font.size = Pt(13.5)
    p_sub.font.bold = True
    p_sub.font.color.rgb = TEXT_WHITE
    p_sub.space_before = Pt(2)

    # Bottom Two Equal Cards (Team & Guide)
    card_y = Inches(4.45)
    card_h = Inches(2.55)
    card_w = Inches(5.72)

    # Left Card: Presented by
    add_card(slide, Inches(0.8), card_y, card_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)
    
    t_box = slide.shapes.add_textbox(Inches(1.1), card_y + Inches(0.18), card_w - Inches(0.5), card_h - Inches(0.35))
    tf_t = t_box.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_right = tf_t.margin_top = tf_t.margin_bottom = 0

    p_th = tf_t.paragraphs[0]
    p_th.text = "PRESENTED BY"
    p_th.font.name = FONT_MAIN
    p_th.font.size = Pt(10.5)
    p_th.font.bold = True
    p_th.font.color.rgb = ACCENT_CYAN

    team_members = [
        ("ABHISHEK PATAROT", "1SZ23CI001"),
        ("MD SALMAN A", "1SZ23CI005"),
        ("PRAJWAL A.N", "1SZ23CI006")
    ]
    for name, usn in team_members:
        p_m = tf_t.add_paragraph()
        p_m.text = f"•  {name}  "
        p_m.font.name = FONT_MAIN
        p_m.font.size = Pt(10.5)
        p_m.font.bold = True
        p_m.font.color.rgb = TEXT_WHITE
        p_m.space_before = Pt(4)

        run_u = p_m.add_run()
        run_u.text = f"({usn})"
        run_u.font.bold = False
        run_u.font.color.rgb = ACCENT_TEAL

    p_dept = tf_t.add_paragraph()
    p_dept.text = "Bachelor of Engineering — AIML"
    p_dept.font.name = FONT_MAIN
    p_dept.font.size = Pt(9)
    p_dept.font.color.rgb = TEXT_MUTED
    p_dept.space_before = Pt(6)

    # Right Card: Under the guidance of
    add_card(slide, Inches(6.813), card_y, card_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)
    
    g_box = slide.shapes.add_textbox(Inches(7.113), card_y + Inches(0.18), card_w - Inches(0.5), card_h - Inches(0.35))
    tf_g = g_box.text_frame
    tf_g.word_wrap = True
    tf_g.margin_left = tf_g.margin_right = tf_g.margin_top = tf_g.margin_bottom = 0

    p_gh = tf_g.paragraphs[0]
    p_gh.text = "UNDER THE GUIDANCE OF"
    p_gh.font.name = FONT_MAIN
    p_gh.font.size = Pt(10.5)
    p_gh.font.bold = True
    p_gh.font.color.rgb = ACCENT_TEAL

    p_gname = tf_g.add_paragraph()
    p_gname.text = "Mrs. BHAVYA B P"
    p_gname.font.name = FONT_MAIN
    p_gname.font.size = Pt(12)
    p_gname.font.bold = True
    p_gname.font.color.rgb = TEXT_WHITE
    p_gname.space_before = Pt(6)

    p_gdesig = tf_g.add_paragraph()
    p_gdesig.text = "Assistant Professor, Dept. of CSE / AIML"
    p_gdesig.font.name = FONT_MAIN
    p_gdesig.font.size = Pt(9.5)
    p_gdesig.font.color.rgb = ACCENT_CYAN
    p_gdesig.space_before = Pt(1)

    p_inst = tf_g.add_paragraph()
    p_inst.text = "Sampoorna Institute of Technology and Research"
    p_inst.font.name = FONT_MAIN
    p_inst.font.size = Pt(10)
    p_inst.font.bold = True
    p_inst.font.color.rgb = TEXT_PRIMARY
    p_inst.space_before = Pt(8)

    p_loc = tf_g.add_paragraph()
    p_loc.text = "Channapatna  |  Affiliated to VTU, Belagavi  |  Academic Year: 2026–27"
    p_loc.font.name = FONT_MAIN
    p_loc.font.size = Pt(8.5)
    p_loc.font.color.rgb = TEXT_MUTED
    p_loc.space_before = Pt(2)


def build_slide_2(prs):
    """SLIDE 2 — TABLE OF CONTENTS (Clean, balanced 12-item roadmap)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Table of Contents", "Presentation Roadmap & Agenda", "Structured presentation flow aligned with VTU academic requirements")
    add_footer(slide, 2)

    # 12 Agenda items organized into 2 clean columns
    agenda_items = [
        ("01", "Abstract", "Executive summary of the intelligent stock prediction system"),
        ("02", "Introduction", "Background, motivation, and multi-model research context"),
        ("03", "Problem Statement", "Challenges in manual market analysis & disparate models"),
        ("04", "Literature Survey", "Formal review of foundational research from the synopsis"),
        ("05", "Existing & Proposed System", "Comparison of conventional approaches vs. INVEST IQ"),
        ("06", "Requirements Specification", "Minimum hardware and software platform requirements"),
        ("07", "Methodology & Workflow", "Step-by-step pipeline from data ingestion to dashboard"),
        ("08", "System Architecture", "Decoupled 3-tier enterprise architecture and data flow"),
        ("09", "Working of the Models", "Core mechanisms of LSTM, ARIMA, Prophet, RF, XGB & FinBERT"),
        ("10", "Decision Engine & SHAP", "Signal aggregation weights, thresholds & explainable AI"),
        ("11", "Testing & Test Cases", "Structured verification table of core system capabilities"),
        ("12", "Results, Conclusion & Future Scope", "Live application screens, key takeaways, and future roadmap")
    ]

    col_w = Inches(5.72)
    row_h = Inches(0.78)
    start_y = Inches(1.52)

    for i, (num, title, desc) in enumerate(agenda_items):
        col_idx = i // 6
        row_idx = i % 6
        left = Inches(0.8) if col_idx == 0 else Inches(6.813)
        top = start_y + row_idx * (row_h + Inches(0.1))

        # Card container
        add_card(slide, left, top, col_w, row_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        # Number pill badge
        add_badge(slide, left + Inches(0.15), top + Inches(0.2), Inches(0.5), Inches(0.38),
                  num, BG_CARD_LIGHT, ACCENT_CYAN, font_size=Pt(10))

        # Text box
        t_box = slide.shapes.add_textbox(left + Inches(0.78), top + Inches(0.12), col_w - Inches(0.9), row_h - Inches(0.2))
        tf = t_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = TEXT_WHITE

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(8.5)
        p2.font.color.rgb = TEXT_MUTED
        p2.space_before = Pt(1)


def build_slide_3(prs):
    """SLIDE 3 — ABSTRACT (Simple, 5-6 points, 30-second understanding)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Abstract", "Project Abstract", "High-level summary of the INVEST IQ decision-support platform")
    add_footer(slide, 3)

    points = [
        ("Intelligent Decision Support",
         "INVEST IQ is an intelligent stock-market decision-support system designed to help investors analyze market trends and minimize speculative risks.",
         ACCENT_CYAN),
        ("Real Market Data Integration",
         "The platform ingests real-time and historical OHLCV market data from Yahoo Finance alongside financial news feeds.",
         ACCENT_TEAL),
        ("Hybrid Multi-Model Analytics",
         "Five complementary models (LSTM, ARIMA, Prophet, Random Forest, and XGBoost) analyze sequential trends, cycles, and price directions.",
         ACCENT_BLUE),
        ("Domain-Specific Sentiment Analysis",
         "FinBERT (a specialized financial transformer) extracts nuanced sentiment signals from market news and financial reports.",
         ACCENT_CYAN),
        ("Unified Decision Engine & SHAP",
         "A weighted Decision Engine combines model outputs into clear BUY, HOLD, or SELL recommendations with confidence scores and SHAP explainability.",
         ACCENT_TEAL),
        ("Interactive Web Dashboard",
         "Presents live predictions, model confidence, sentiment timelines, portfolio tracking, and price alerts through a modern web UI.",
         ACCENT_BLUE)
    ]

    card_w = Inches(11.733)
    card_h = Inches(0.74)
    start_y = Inches(1.52)

    for i, (title, desc, color) in enumerate(points):
        top = start_y + i * (card_h + Inches(0.12))
        add_card(slide, Inches(0.8), top, card_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        # Left accent strip
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), top, Inches(0.08), card_h)
        strip.fill.solid()
        strip.fill.fore_color.rgb = color
        strip.line.color.rgb = color

        # Text box
        t_box = slide.shapes.add_textbox(Inches(1.05), top + Inches(0.12), card_w - Inches(0.4), card_h - Inches(0.2))
        tf = t_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

        p = tf.paragraphs[0]
        p.text = f"•  {title}: "
        p.font.name = FONT_MAIN
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = color

        run = p.add_run()
        run.text = desc
        run.font.bold = False
        run.font.color.rgb = TEXT_PRIMARY


def build_slide_4(prs):
    """SLIDE 4 — INTRODUCTION (Simple background & visual flow)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Introduction", "Background & Motivation", "The need for unified multi-model forecasting and explainability")
    add_footer(slide, 4)

    # Left Container: 5 Core Bullet Points
    left_w = Inches(6.8)
    left_h = Inches(5.15)
    add_card(slide, Inches(0.8), Inches(1.55), left_w, left_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

    t_box = slide.shapes.add_textbox(Inches(1.05), Inches(1.75), left_w - Inches(0.5), left_h - Inches(0.4))
    tf = t_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p_head = tf.paragraphs[0]
    p_head.text = "KEY MARKET REALITIES"
    p_head.font.name = FONT_MAIN
    p_head.font.size = Pt(11)
    p_head.font.bold = True
    p_head.font.color.rgb = ACCENT_CYAN

    bullets = [
        ("Multi-Factor Markets", "Stock prices are driven by historical price trends, statistical patterns, macroeconomic events, and investor psychology."),
        ("Diverse Model Strengths", "Different machine-learning algorithms capture distinct dynamics (e.g., LSTM models temporal sequences, ARIMA captures statistical trends)."),
        ("Financial News Impact", "Breaking news and regulatory announcements trigger rapid sentiment shifts that historical price charts alone cannot foresee."),
        ("Limitations of Single Models", "Relying on any single model leads to bias, overfitting, and inaccurate signals during volatile market conditions."),
        ("INVEST IQ Objective", "Combines hybrid machine learning, news sentiment, and explainable AI to provide retail investors with a reliable decision-support system.")
    ]

    for title, desc in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {title}: "
        p.font.name = FONT_MAIN
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = ACCENT_TEAL
        p.space_before = Pt(10)

        run = p.add_run()
        run.text = desc
        run.font.bold = False
        run.font.color.rgb = TEXT_PRIMARY

    # Right Container: Simple Visual Conceptual Flow
    right_w = Inches(4.65)
    right_h = Inches(5.15)
    add_card(slide, Inches(7.88), Inches(1.55), right_w, right_h, bg_color=BG_CARD_LIGHT, border_color=BORDER_SLATE)

    v_head = slide.shapes.add_textbox(Inches(8.15), Inches(1.75), right_w - Inches(0.5), Inches(0.4))
    tf_vh = v_head.text_frame
    tf_vh.word_wrap = True
    tf_vh.margin_left = tf_vh.margin_right = tf_vh.margin_top = tf_vh.margin_bottom = 0
    p_vh = tf_vh.paragraphs[0]
    p_vh.text = "CONCEPTUAL FLOW"
    p_vh.font.name = FONT_MAIN
    p_vh.font.size = Pt(11)
    p_vh.font.bold = True
    p_vh.font.color.rgb = ACCENT_CYAN

    # 4 Flow Steps with arrows
    steps = [
        ("Market Data + News", "Real OHLCV prices, volume & financial articles", ACCENT_CYAN),
        ("AI / ML Analysis", "Hybrid models (LSTM, ARIMA, Prophet, RF, XGB) + FinBERT", ACCENT_TEAL),
        ("Decision Support", "Weighted aggregation engine + SHAP explainability", ACCENT_BLUE),
        ("User Dashboard", "Interactive forecasts, portfolio insights & instant alerts", ACCENT_CYAN)
    ]

    step_y = Inches(2.25)
    step_h = Inches(0.85)

    for i, (stitle, sdesc, scolor) in enumerate(steps):
        sy = step_y + i * (step_h + Inches(0.32))
        add_card(slide, Inches(8.15), sy, right_w - Inches(0.5), step_h, bg_color=BG_CARD, border_color=scolor, border_width=1)

        st_box = slide.shapes.add_textbox(Inches(8.3), sy + Inches(0.12), right_w - Inches(0.8), step_h - Inches(0.24))
        stf = st_box.text_frame
        stf.word_wrap = True
        stf.margin_left = stf.margin_right = stf.margin_top = stf.margin_bottom = 0

        sp1 = stf.paragraphs[0]
        sp1.text = stitle
        sp1.font.name = FONT_MAIN
        sp1.font.size = Pt(11)
        sp1.font.bold = True
        sp1.font.color.rgb = scolor

        sp2 = stf.add_paragraph()
        sp2.text = sdesc
        sp2.font.name = FONT_MAIN
        sp2.font.size = Pt(8.5)
        sp2.font.color.rgb = TEXT_MUTED
        sp2.space_before = Pt(2)

        # Arrow down (between cards)
        if i < len(steps) - 1:
            arrow_box = slide.shapes.add_textbox(Inches(8.15), sy + step_h, right_w - Inches(0.5), Inches(0.32))
            atf = arrow_box.text_frame
            atf.word_wrap = False
            atf.margin_left = atf.margin_right = atf.margin_top = atf.margin_bottom = 0
            ap = atf.paragraphs[0]
            ap.alignment = PP_ALIGN.CENTER
            ap.text = "↓"
            ap.font.name = FONT_MAIN
            ap.font.size = Pt(14)
            ap.font.bold = True
            ap.font.color.rgb = TEXT_MUTED


def build_slide_5(prs):
    """SLIDE 5 — PROBLEM STATEMENT (Clear heading, quote box & 6 simple problems)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Problem Statement", "Research Problem Statement", "Core bottlenecks currently faced by investors and automated systems")
    add_footer(slide, 5)

    # Formal Quote Card at Top
    quote_card = add_card(slide, Inches(0.8), Inches(1.52), Inches(11.733), Inches(1.15), bg_color=BG_CARD_LIGHT, border_color=BORDER_CYAN, border_width=1)
    q_box = slide.shapes.add_textbox(Inches(1.1), Inches(1.65), Inches(11.133), Inches(0.9))
    tf_q = q_box.text_frame
    tf_q.word_wrap = True
    tf_q.margin_left = tf_q.margin_right = tf_q.margin_top = tf_q.margin_bottom = 0

    pq1 = tf_q.paragraphs[0]
    pq1.text = "CORE PROBLEM STATEMENT"
    pq1.font.name = FONT_MAIN
    pq1.font.size = Pt(9.5)
    pq1.font.bold = True
    pq1.font.color.rgb = ACCENT_CYAN

    pq2 = tf_q.add_paragraph()
    pq2.text = '"Investors have to analyze large amounts of market data, technical indicators and financial news manually. Individual prediction models may provide different results, making it difficult to form a unified and explainable view of the market."'
    pq2.font.name = FONT_MAIN
    pq2.font.size = Pt(11.5)
    pq2.font.bold = True
    pq2.font.color.rgb = TEXT_WHITE
    pq2.space_before = Pt(3)

    # 6 Main Problems Grid (3 columns x 2 rows)
    problems = [
        ("Large Volume of Financial Data",
         "Tracking daily prices, volumes, and technical metrics across dozens of stocks creates severe information overload.",
         ACCENT_CYAN),
        ("Multiple Conflicting Predictions",
         "Individual forecasting algorithms frequently generate contradictory directional signals with no unified consensus.",
         ACCENT_TEAL),
        ("Difficulty Analyzing News Sentiment",
         "Manually processing high volumes of fast-moving financial news and social discussions in real time is impractical.",
         ACCENT_BLUE),
        ("Lack of Unified Decision Support",
         "Most platforms treat price technicals and news sentiment as isolated tools rather than synthesizing them into one action.",
         ACCENT_CYAN),
        ("Limited Model Explainability",
         "Complex neural networks function as 'black boxes', failing to reveal the underlying factors driving predictions.",
         ACCENT_TEAL),
        ("Time-Consuming Manual Analysis",
         "Manual comparison across multiple platforms introduces delay, causing missed opportunities and emotional trading.",
         ACCENT_BLUE)
    ]

    card_w = Inches(3.72)
    card_h = Inches(1.8)
    start_x = Inches(0.8)
    gap_x = Inches(0.28)
    start_y = Inches(2.9)
    gap_y = Inches(0.25)

    for i, (title, desc, color) in enumerate(problems):
        row = i // 3
        col = i % 3
        left = start_x + col * (card_w + gap_x)
        top = start_y + row * (card_h + gap_y)

        add_card(slide, left, top, card_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        # Top tag
        add_badge(slide, left + Inches(0.18), top + Inches(0.18), Inches(0.7), Inches(0.26),
                  f"0{i+1}", BG_CARD_LIGHT, color, font_size=Pt(8))

        t_box = slide.shapes.add_textbox(left + Inches(0.18), top + Inches(0.52), card_w - Inches(0.36), card_h - Inches(0.6))
        tf = t_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = TEXT_WHITE

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(9)
        p2.font.color.rgb = TEXT_MUTED
        p2.space_before = Pt(4)


def build_slide_6(prs):
    """SLIDE 6 — LITERATURE SURVEY (From official INVEST IQ synopsis)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Literature Survey", "Literature Survey", "Formal review of foundational papers and methodologies from project synopsis")
    add_footer(slide, 6)

    # Academic Survey Table
    rows = 6
    cols = 4
    top = Inches(1.52)
    left = Inches(0.8)
    width = Inches(11.733)
    height = Inches(4.35)

    table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table

    # Column widths
    table.columns[0].width = Inches(2.5)   # Author / Study
    table.columns[1].width = Inches(2.2)   # Method
    table.columns[2].width = Inches(3.6)   # Main Finding
    table.columns[3].width = Inches(3.433) # Limitation / Relevance

    headers = ["Author / Study", "Method", "Main Finding", "Limitation / Relevance to INVEST IQ"]
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = BG_CARD_LIGHT
        cell.text_frame.margin_left = Inches(0.1)
        cell.text_frame.margin_right = Inches(0.1)
        cell.text_frame.margin_top = Inches(0.08)
        cell.text_frame.margin_bottom = Inches(0.08)
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT_MAIN
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = ACCENT_CYAN

    # Data from official synopsis Chapter 2
    data = [
        ("LSTM-Based Stock Prediction\n(IEEE, 2020)",
         "Long Short-Term Memory\n(LSTM Networks)",
         "LSTM significantly outperforms traditional ARIMA in capturing non-linear temporal dependencies in financial time series.",
         "Relied solely on historical price data; did not incorporate market sentiment or financial news analysis."),

        ("Sentiment Analysis for Markets\n(IEEE, 2021)",
         "Twitter Sentiment Analysis +\nMachine Learning",
         "Demonstrated that incorporating social media sentiment improves prediction accuracy by 8–12% over price-only models.",
         "Limited to Twitter data; lacked integration of multi-source financial news or finance-specific NLP models."),

        ("Ensemble ML for Stock Prediction\n(IEEE Access, 2022)",
         "Random Forest, XGBoost &\nGradient Boosting",
         "Ensemble methods achieve higher accuracy and lower variance compared to individual standalone models.",
         "Lacked integration with deep learning and sentiment analysis; relied strictly on historical numerical data."),

        ("FinBERT for Financial Sentiment\n(IEEE, 2023)",
         "FinBERT (Domain-Specific\nBERT Pre-trained Model)",
         "Achieved superior financial sentiment classification performance compared to general-purpose NLP models (VADER).",
         "Not integrated into a complete end-to-end stock prediction pipeline with actionable investment recommendations."),

        ("Explainable AI in Finance\n(IEEE, 2024–2025)",
         "SHAP (Shapley Additive exPlanations) & LIME",
         "Provides transparent explanations for model predictions, significantly increasing investor trust and compliance.",
         "Most existing prediction systems omit explainability, limiting adoption by retail investors who require clear justification.")
    ]

    for i, row in enumerate(data):
        for j, val in enumerate(row):
            cell = table.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = BG_CARD if i % 2 == 0 else BG_CARD_ALT
            cell.text_frame.margin_left = Inches(0.1)
            cell.text_frame.margin_right = Inches(0.1)
            cell.text_frame.margin_top = Inches(0.06)
            cell.text_frame.margin_bottom = Inches(0.06)
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_MAIN
            p.font.size = Pt(8.5)
            if j == 0:
                p.font.bold = True
                p.font.color.rgb = TEXT_WHITE
            elif j == 1:
                p.font.color.rgb = ACCENT_TEAL
            else:
                p.font.color.rgb = TEXT_PRIMARY

    # Research Gap Box at bottom
    rg_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(6.0), Inches(11.733), Inches(0.72))
    rg_box.fill.solid()
    rg_box.fill.fore_color.rgb = BG_CARD_LIGHT
    rg_box.line.color.rgb = BORDER_CYAN
    rg_box.line.width = Pt(1)

    tf_rg = rg_box.text_frame
    tf_rg.word_wrap = True
    tf_rg.margin_left = tf_rg.margin_right = tf_rg.margin_top = tf_rg.margin_bottom = 0
    p_rg1 = tf_rg.paragraphs[0]
    p_rg1.text = "RESEARCH GAP IDENTIFIED"
    p_rg1.font.name = FONT_MAIN
    p_rg1.font.size = Pt(9)
    p_rg1.font.bold = True
    p_rg1.font.color.rgb = ACCENT_CYAN

    p_rg2 = tf_rg.add_paragraph()
    p_rg2.text = '"Existing approaches often focus on individual prediction techniques, while INVEST IQ combines multiple models, financial sentiment and explainability into a unified decision-support workflow."'
    p_rg2.font.name = FONT_MAIN
    p_rg2.font.size = Pt(10)
    p_rg2.font.bold = True
    p_rg2.font.color.rgb = TEXT_WHITE
    p_rg2.space_before = Pt(2)


def build_slide_7(prs):
    """SLIDE 7 — EXISTING SYSTEM (Approaches & Limitations Flow)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Existing System", "Existing System & Limitations", "Analysis of conventional approaches and operational bottlenecks")
    add_footer(slide, 7)

    # Left Card: Conventional Approaches
    left_w = Inches(6.8)
    left_h = Inches(5.15)
    add_card(slide, Inches(0.8), Inches(1.55), left_w, left_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

    t_box = slide.shapes.add_textbox(Inches(1.1), Inches(1.75), left_w - Inches(0.6), left_h - Inches(0.4))
    tf = t_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p_head = tf.paragraphs[0]
    p_head.text = "COMMON CONVENTIONAL APPROACHES"
    p_head.font.name = FONT_MAIN
    p_head.font.size = Pt(11)
    p_head.font.bold = True
    p_head.font.color.rgb = ACCENT_CYAN

    approaches = [
        ("Single-Model Stock Prediction", "Most tools rely exclusively on a single algorithm (e.g., only LSTM or only ARIMA), making them vulnerable to individual model blind spots."),
        ("Traditional Technical Analysis", "Uses static mathematical indicators (RSI, MACD, Bollinger Bands) without learning non-linear market patterns."),
        ("Isolated Sentiment Tools", "News sentiment platforms exist independently from price forecasting tools, offering no cohesive recommendation."),
        ("Manual Comparison of Predictions", "Investors are left to compare disparate predictions and indicators manually without a standardized weighting mechanism."),
        ("Limited Explainability", "Existing AI systems output raw numbers or signals without providing transparent rationale regarding contributing features."),
        ("Fragmented Information Sources", "Market charts, financial news, portfolio metrics, and alert triggers are spread across multiple disconnected applications.")
    ]

    for title, desc in approaches:
        p = tf.add_paragraph()
        p.text = f"•  {title}: "
        p.font.name = FONT_MAIN
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = ACCENT_TEAL
        p.space_before = Pt(8)

        run = p.add_run()
        run.text = desc
        run.font.bold = False
        run.font.color.rgb = TEXT_PRIMARY

    # Right Card: The Limitations Chain
    right_w = Inches(4.65)
    right_h = Inches(5.15)
    add_card(slide, Inches(7.88), Inches(1.55), right_w, right_h, bg_color=BG_CARD_LIGHT, border_color=BORDER_SLATE)

    r_box = slide.shapes.add_textbox(Inches(8.15), Inches(1.75), right_w - Inches(0.5), Inches(0.4))
    rtf = r_box.text_frame
    rtf.word_wrap = True
    rtf.margin_left = rtf.margin_right = rtf.margin_top = rtf.margin_bottom = 0
    rp = rtf.paragraphs[0]
    rp.text = "OPERATIONAL BOTTLENECK CHAIN"
    rp.font.name = FONT_MAIN
    rp.font.size = Pt(11)
    rp.font.bold = True
    rp.font.color.rgb = ACCENT_AMBER

    chain = [
        ("Data Fragmentation", "Disjointed financial news feeds, technical charts & ticker data"),
        ("Multiple Independent Predictions", "Conflicting signals without any automated consensus mechanism"),
        ("Manual Interpretation", "High cognitive load, emotional bias, and delayed trade decisions"),
        ("Limited Explainability", "Lack of transparency into how or why a recommendation was made")
    ]

    step_y = Inches(2.25)
    step_h = Inches(0.85)

    for i, (ctitle, cdesc) in enumerate(chain):
        sy = step_y + i * (step_h + Inches(0.32))
        add_card(slide, Inches(8.15), sy, right_w - Inches(0.5), step_h, bg_color=BG_CARD, border_color=ACCENT_AMBER, border_width=1)

        c_box = slide.shapes.add_textbox(Inches(8.3), sy + Inches(0.12), right_w - Inches(0.8), step_h - Inches(0.24))
        ctf = c_box.text_frame
        ctf.word_wrap = True
        ctf.margin_left = ctf.margin_right = ctf.margin_top = ctf.margin_bottom = 0

        cp1 = ctf.paragraphs[0]
        cp1.text = ctitle
        cp1.font.name = FONT_MAIN
        cp1.font.size = Pt(11)
        cp1.font.bold = True
        cp1.font.color.rgb = ACCENT_AMBER

        cp2 = ctf.add_paragraph()
        cp2.text = cdesc
        cp2.font.name = FONT_MAIN
        cp2.font.size = Pt(8.5)
        cp2.font.color.rgb = TEXT_MUTED
        cp2.space_before = Pt(2)

        if i < len(chain) - 1:
            arrow_box = slide.shapes.add_textbox(Inches(8.15), sy + step_h, right_w - Inches(0.5), Inches(0.32))
            atf = arrow_box.text_frame
            atf.word_wrap = False
            atf.margin_left = atf.margin_right = atf.margin_top = atf.margin_bottom = 0
            ap = atf.paragraphs[0]
            ap.alignment = PP_ALIGN.CENTER
            ap.text = "↓"
            ap.font.name = FONT_MAIN
            ap.font.size = Pt(14)
            ap.font.bold = True
            ap.font.color.rgb = ACCENT_AMBER


def build_slide_8(prs):
    """SLIDE 8 — PROPOSED SYSTEM (Clear pipeline & 4 key benefits)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Proposed System", "Proposed System — INVEST IQ", "End-to-end multi-model, sentiment-aware, and explainable decision framework")
    add_footer(slide, 8)

    # Top Half: Solution Pipeline Flow (Horizontal Step Cards)
    pipe_steps = [
        ("01. INGESTION", "Real Market Data\n+ Financial News", ACCENT_CYAN),
        ("02. PREPROCESS", "Cleaning, Scaling\n& Tech Features", ACCENT_TEAL),
        ("03. AI MODELS", "5 ML Models\n+ FinBERT NLP", ACCENT_BLUE),
        ("04. AGGREGATE", "Weighted Decision\nEngine", ACCENT_CYAN),
        ("05. OUTPUT", "BUY / HOLD / SELL\n+ SHAP Explanations", ACCENT_TEAL)
    ]

    p_w = Inches(2.18)
    p_h = Inches(1.3)
    p_start_x = Inches(0.8)
    p_gap = Inches(0.2)
    p_top = Inches(1.55)

    for i, (p_tag, p_desc, p_col) in enumerate(pipe_steps):
        px = p_start_x + i * (p_w + p_gap)
        add_card(slide, px, p_top, p_w, p_h, bg_color=BG_CARD, border_color=p_col, border_width=1)

        t_box = slide.shapes.add_textbox(px + Inches(0.12), p_top + Inches(0.15), p_w - Inches(0.24), p_h - Inches(0.3))
        tf = t_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

        p1 = tf.paragraphs[0]
        p1.text = p_tag
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(9.5)
        p1.font.bold = True
        p1.font.color.rgb = p_col

        p2 = tf.add_paragraph()
        p2.text = p_desc
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(10)
        p2.font.bold = True
        p2.font.color.rgb = TEXT_WHITE
        p2.space_before = Pt(4)

        # Arrow between cards
        if i < len(pipe_steps) - 1:
            arr_box = slide.shapes.add_textbox(px + p_w, p_top + Inches(0.4), p_gap, Inches(0.5))
            atf = arr_box.text_frame
            atf.word_wrap = False
            atf.margin_left = atf.margin_right = atf.margin_top = atf.margin_bottom = 0
            ap = atf.paragraphs[0]
            ap.alignment = PP_ALIGN.CENTER
            ap.text = "→"
            ap.font.name = FONT_MAIN
            ap.font.size = Pt(16)
            ap.font.bold = True
            ap.font.color.rgb = TEXT_MUTED

    # Bottom Half: 4 Distinct Project Advantages (4 Cards in a row)
    adv_top = Inches(3.2)
    adv_w = Inches(2.78)
    adv_h = Inches(3.45)
    adv_gap = Inches(0.2)

    advantages = [
        ("Multi-Model Analysis",
         "Combines 5 diverse ML & statistical models (LSTM, ARIMA, Prophet, Random Forest, and XGBoost) to eliminate individual model bias and capture multifaceted market behaviours.",
         ACCENT_CYAN),
        ("Real Market Data",
         "Direct integration with live financial APIs (Yahoo Finance) for real OHLCV price histories and quotes across major indices and stocks without synthetic fabrication.",
         ACCENT_TEAL),
        ("Financial Sentiment",
         "Harnesses FinBERT, a domain-adapted transformer pre-trained on financial text, to quantify news sentiment and detect sudden shifts in investor psychology.",
         ACCENT_BLUE),
        ("Explainable Support",
         "Integrates SHAP (SHapley Additive exPlanations) to transparently illustrate the exact technical and sentiment factors driving each BUY, HOLD, or SELL signal.",
         ACCENT_CYAN)
    ]

    for i, (atitle, adesc, acol) in enumerate(advantages):
        ax = Inches(0.8) + i * (adv_w + adv_gap)
        add_card(slide, ax, adv_top, adv_w, adv_h, bg_color=BG_CARD_LIGHT, border_color=BORDER_SLATE)

        # Top tag
        add_badge(slide, ax + Inches(0.18), adv_top + Inches(0.2), Inches(0.6), Inches(0.26),
                  f"0{i+1}", BG_CARD, acol, font_size=Pt(8.5))

        t_box = slide.shapes.add_textbox(ax + Inches(0.18), adv_top + Inches(0.6), adv_w - Inches(0.36), adv_h - Inches(0.8))
        tf = t_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

        p1 = tf.paragraphs[0]
        p1.text = atitle
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(12)
        p1.font.bold = True
        p1.font.color.rgb = acol

        p2 = tf.add_paragraph()
        p2.text = adesc
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = TEXT_PRIMARY
        p2.space_before = Pt(8)


def build_slide_9(prs):
    """SLIDE 9 — REQUIREMENTS (Hardware & Software specifications from documentation)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Requirements", "Requirements Specification", "Hardware and software platform configurations as specified in project documentation")
    add_footer(slide, 9)

    card_w = Inches(5.72)
    card_h = Inches(5.15)
    card_y = Inches(1.55)

    # Left Card: Hardware Requirements
    add_card(slide, Inches(0.8), card_y, card_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

    h_box = slide.shapes.add_textbox(Inches(1.1), card_y + Inches(0.25), card_w - Inches(0.6), card_h - Inches(0.5))
    tf_h = h_box.text_frame
    tf_h.word_wrap = True
    tf_h.margin_left = tf_h.margin_right = tf_h.margin_top = tf_h.margin_bottom = 0

    ph1 = tf_h.paragraphs[0]
    ph1.text = "HARDWARE REQUIREMENTS"
    ph1.font.name = FONT_MAIN
    ph1.font.size = Pt(12)
    ph1.font.bold = True
    ph1.font.color.rgb = ACCENT_CYAN

    hw_specs = [
        ("Processor", "Intel Core i5 or above (multi-core architecture recommended)"),
        ("System Memory", "Minimum 8 GB RAM (16 GB recommended for ML inference & PyTorch)"),
        ("Storage Capacity", "20 GB or above available SSD / HDD storage space"),
        ("GPU Support", "Optional / Recommended (NVIDIA CUDA acceleration for deep learning)"),
        ("Network Connectivity", "Stable High-Speed Internet connection for real-time market data APIs")
    ]

    for label, val in hw_specs:
        p = tf_h.add_paragraph()
        p.text = f"•  {label}: "
        p.font.name = FONT_MAIN
        p.font.size = Pt(10.5)
        p.font.bold = True
        p.font.color.rgb = ACCENT_TEAL
        p.space_before = Pt(14)

        run = p.add_run()
        run.text = val
        run.font.bold = False
        run.font.color.rgb = TEXT_PRIMARY

    # Right Card: Software Requirements
    add_card(slide, Inches(6.813), card_y, card_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

    s_box = slide.shapes.add_textbox(Inches(7.113), card_y + Inches(0.25), card_w - Inches(0.6), card_h - Inches(0.5))
    tf_s = s_box.text_frame
    tf_s.word_wrap = True
    tf_s.margin_left = tf_s.margin_right = tf_s.margin_top = tf_s.margin_bottom = 0

    ps1 = tf_s.paragraphs[0]
    ps1.text = "SOFTWARE REQUIREMENTS"
    ps1.font.name = FONT_MAIN
    ps1.font.size = Pt(12)
    ps1.font.bold = True
    ps1.font.color.rgb = ACCENT_TEAL

    sw_specs = [
        ("Operating System", "Windows 10 / 11 or Linux (Ubuntu 22.04 LTS)"),
        ("Core Programming", "Python 3.10+ (AI Service & Core API), TypeScript (Next.js Frontend)"),
        ("API & Backend", "FastAPI (High-performance asynchronous Python web framework)"),
        ("Frontend Dashboard", "Next.js 15, React, Tailwind CSS / Vanilla CSS, Plotly / Recharts"),
        ("Database & In-Memory", "PostgreSQL (Relational persistence), Redis (In-memory cache)"),
        ("Machine Learning", "PyTorch, Scikit-learn, XGBoost, statsmodels (ARIMA), Facebook Prophet"),
        ("NLP & Explainability", "Hugging Face Transformers (FinBERT), SHAP (Explainable AI)"),
        ("Data Extraction & Tools", "yfinance, pandas, NumPy, Git version control")
    ]

    for label, val in sw_specs:
        p = tf_s.add_paragraph()
        p.text = f"•  {label}: "
        p.font.name = FONT_MAIN
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = ACCENT_CYAN
        p.space_before = Pt(8)

        run = p.add_run()
        run.text = val
        run.font.bold = False
        run.font.color.rgb = TEXT_PRIMARY


def build_slide_10(prs):
    """SLIDE 10 — METHODOLOGY (8 structured steps with 1-sentence descriptions)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Methodology", "Methodology & Execution Pipeline", "Sequential processing workflow from raw market ingestion to actionable output")
    add_footer(slide, 10)

    # 8 Steps arranged in 2 columns of 4 cards
    steps = [
        ("1. Data Collection",
         "Ingests real OHLCV historical prices via Yahoo Finance and live financial news articles.",
         ACCENT_CYAN),
        ("2. Data Preprocessing",
         "Handles missing values, verifies chronological integrity, and normalizes price features.",
         ACCENT_TEAL),
        ("3. Feature Engineering",
         "Computes technical indicators (RSI, MACD, Bollinger Bands, Moving Averages) for models.",
         ACCENT_BLUE),
        ("4. ML Model Prediction",
         "Generates forecasts concurrently using LSTM, ARIMA, Prophet, Random Forest, and XGBoost.",
         ACCENT_CYAN),
        ("5. Sentiment Analysis",
         "FinBERT evaluates news headlines to generate a calibrated financial market sentiment score.",
         ACCENT_TEAL),
        ("6. Decision Engine",
         "Combines model predictions and news sentiment using a calibrated weighted voting mechanism.",
         ACCENT_BLUE),
        ("7. SHAP Explainability",
         "Computes Shapley additive values to quantify the contribution of each input feature.",
         ACCENT_CYAN),
        ("8. Dashboard Output",
         "Presents actionable recommendations, forecast charts, and real-time alerts on the web UI.",
         ACCENT_TEAL)
    ]

    col_w = Inches(5.72)
    card_h = Inches(1.15)
    start_y = Inches(1.55)
    gap_y = Inches(0.18)

    for i, (title, desc, color) in enumerate(steps):
        col_idx = i // 4
        row_idx = i % 4
        left = Inches(0.8) if col_idx == 0 else Inches(6.813)
        top = start_y + row_idx * (card_h + gap_y)

        add_card(slide, left, top, col_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        # Left color strip
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, Inches(0.08), card_h)
        strip.fill.solid()
        strip.fill.fore_color.rgb = color
        strip.line.color.rgb = color

        t_box = slide.shapes.add_textbox(left + Inches(0.22), top + Inches(0.14), col_w - Inches(0.35), card_h - Inches(0.28))
        tf = t_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(11.5)
        p1.font.bold = True
        p1.font.color.rgb = color

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = TEXT_PRIMARY
        p2.space_before = Pt(4)


def build_slide_11(prs):
    """SLIDE 11 — SYSTEM ARCHITECTURE (Clean, un-crowded diagram)."""
    slide = add_dark_slide(prs)
    add_header(slide, "System Architecture", "System Architecture", "Decoupled 3-tier enterprise architecture supporting real-time AI inference")
    add_footer(slide, 11)

    # Level 1: Data Ingestion (Top)
    add_card(slide, Inches(3.6), Inches(1.5), Inches(6.133), Inches(0.65), bg_color=BG_CARD_LIGHT, border_color=BORDER_CYAN, border_width=1)
    b1 = slide.shapes.add_textbox(Inches(3.7), Inches(1.58), Inches(5.933), Inches(0.48))
    tf1 = b1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = tf1.margin_right = tf1.margin_top = tf1.margin_bottom = 0
    p1 = tf1.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.text = "EXTERNAL DATA SOURCES (Yahoo Finance API | Financial News RSS)"
    p1.font.name = FONT_MAIN
    p1.font.size = Pt(10)
    p1.font.bold = True
    p1.font.color.rgb = ACCENT_CYAN

    # Arrow 1: Down to Validation
    a1 = slide.shapes.add_textbox(Inches(6.3), Inches(2.13), Inches(0.7), Inches(0.25))
    a1.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    a1.text_frame.paragraphs[0].text = "↓"
    a1.text_frame.paragraphs[0].font.size = Pt(13)
    a1.text_frame.paragraphs[0].font.color.rgb = ACCENT_CYAN

    # Level 2: Validation & Storage
    add_card(slide, Inches(3.6), Inches(2.38), Inches(6.133), Inches(0.65), bg_color=BG_CARD, border_color=BORDER_SLATE)
    b2 = slide.shapes.add_textbox(Inches(3.7), Inches(2.46), Inches(5.933), Inches(0.48))
    tf2 = b2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = tf2.margin_right = tf2.margin_top = tf2.margin_bottom = 0
    p2 = tf2.paragraphs[0]
    p2.alignment = PP_ALIGN.CENTER
    p2.text = "DATA VALIDATION & STORAGE (PostgreSQL Database + Redis In-Memory Cache)"
    p2.font.name = FONT_MAIN
    p2.font.size = Pt(10)
    p2.font.bold = True
    p2.font.color.rgb = ACCENT_TEAL

    # Branching Arrows: Down-Left to Core API and Down-Right to AI Service
    a_left = slide.shapes.add_textbox(Inches(2.3), Inches(3.02), Inches(0.7), Inches(0.24))
    a_left.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    a_left.text_frame.paragraphs[0].text = "↙"
    a_left.text_frame.paragraphs[0].font.size = Pt(13)
    a_left.text_frame.paragraphs[0].font.color.rgb = ACCENT_CYAN

    a_right = slide.shapes.add_textbox(Inches(8.3), Inches(3.02), Inches(0.7), Inches(0.24))
    a_right.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    a_right.text_frame.paragraphs[0].text = "↘"
    a_right.text_frame.paragraphs[0].font.size = Pt(13)
    a_right.text_frame.paragraphs[0].font.color.rgb = ACCENT_TEAL

    # Level 3: Dual Services (Core API vs AI Service)
    # Left: Core API (Portfolio, Watchlist, Alerts)
    add_card(slide, Inches(0.8), Inches(3.28), Inches(3.6), Inches(2.05), bg_color=BG_CARD, border_color=BORDER_SLATE)
    b_core = slide.shapes.add_textbox(Inches(1.0), Inches(3.42), Inches(3.2), Inches(1.8))
    tfc = b_core.text_frame
    tfc.word_wrap = True
    tfc.margin_left = tfc.margin_right = tfc.margin_top = tfc.margin_bottom = 0
    pc1 = tfc.paragraphs[0]
    pc1.text = "CORE API (FastAPI)"
    pc1.font.name = FONT_MAIN
    pc1.font.size = Pt(11)
    pc1.font.bold = True
    pc1.font.color.rgb = ACCENT_CYAN
    pc2 = tfc.add_paragraph()
    pc2.text = "• User Auth & JWT Security\n• Portfolio Tracking\n• Watchlist Management\n• Dynamic Price Alerts Engine"
    pc2.font.name = FONT_MAIN
    pc2.font.size = Pt(9.5)
    pc2.font.color.rgb = TEXT_PRIMARY
    pc2.space_before = Pt(6)

    # Right: AI Service Pipeline
    add_card(slide, Inches(4.7), Inches(3.28), Inches(7.833), Inches(2.05), bg_color=BG_CARD_LIGHT, border_color=BORDER_TEAL, border_width=1)
    b_ai = slide.shapes.add_textbox(Inches(4.9), Inches(3.38), Inches(7.4), Inches(0.35))
    tfai = b_ai.text_frame
    tfai.word_wrap = True
    tfai.margin_left = tfai.margin_right = tfai.margin_top = tfai.margin_bottom = 0
    pai1 = tfai.paragraphs[0]
    pai1.text = "AI SERVICE PIPELINE (FastAPI Microservice)"
    pai1.font.name = FONT_MAIN
    pai1.font.size = Pt(10.5)
    pai1.font.bold = True
    pai1.font.color.rgb = ACCENT_TEAL

    # Inside AI Service: 5 ML Models + FinBERT
    models_box = [
        ("LSTM", "Sequential DL"),
        ("ARIMA", "Statistical TS"),
        ("Prophet", "Trend/Season"),
        ("Random Forest", "Tree Classifier"),
        ("XGBoost", "Gradient Boost"),
        ("FinBERT", "News Sentiment")
    ]
    m_w = Inches(1.15)
    m_h = Inches(0.62)
    m_start_x = Inches(4.9)
    m_gap = Inches(0.12)
    m_y = Inches(3.75)

    for i, (mname, msub) in enumerate(models_box):
        mx = m_start_x + i * (m_w + m_gap)
        add_card(slide, mx, m_y, m_w, m_h, bg_color=BG_CARD, border_color=BORDER_SLATE)
        mb = slide.shapes.add_textbox(mx + Inches(0.04), m_y + Inches(0.07), m_w - Inches(0.08), m_h - Inches(0.14))
        mtf = mb.text_frame
        mtf.word_wrap = True
        mtf.margin_left = mtf.margin_right = mtf.margin_top = mtf.margin_bottom = 0
        mp1 = mtf.paragraphs[0]
        mp1.alignment = PP_ALIGN.CENTER
        mp1.text = mname
        mp1.font.name = FONT_MAIN
        mp1.font.size = Pt(9)
        mp1.font.bold = True
        mp1.font.color.rgb = ACCENT_CYAN
        mp2 = mtf.add_paragraph()
        mp2.alignment = PP_ALIGN.CENTER
        mp2.text = msub
        mp2.font.name = FONT_MAIN
        mp2.font.size = Pt(7.5)
        mp2.font.color.rgb = TEXT_MUTED

    # Decision Engine & SHAP sub-bar inside AI Service
    add_card(slide, Inches(4.9), Inches(4.48), Inches(7.433), Inches(0.72), bg_color=BG_CARD, border_color=BORDER_CYAN, border_width=1)
    b_de = slide.shapes.add_textbox(Inches(5.05), Inches(4.55), Inches(7.133), Inches(0.58))
    tfde = b_de.text_frame
    tfde.word_wrap = True
    tfde.margin_left = tfde.margin_right = tfde.margin_top = tfde.margin_bottom = 0
    pde1 = tfde.paragraphs[0]
    pde1.alignment = PP_ALIGN.CENTER
    pde1.text = "DECISION ENGINE & SHAP EXPLAINABILITY"
    pde1.font.name = FONT_MAIN
    pde1.font.size = Pt(9.5)
    pde1.font.bold = True
    pde1.font.color.rgb = ACCENT_CYAN
    pde2 = tfde.add_paragraph()
    pde2.alignment = PP_ALIGN.CENTER
    pde2.text = "Weighted Model Voting  →  BUY / HOLD / SELL Recommendation  →  SHAP Feature Attribution"
    pde2.font.name = FONT_MAIN
    pde2.font.size = Pt(8.5)
    pde2.font.color.rgb = TEXT_PRIMARY
    pde2.space_before = Pt(2)

    # Down Arrows from Core API & AI Service to User Presentation Layer
    a_down_l = slide.shapes.add_textbox(Inches(2.3), Inches(5.34), Inches(0.7), Inches(0.28))
    a_down_l.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    a_down_l.text_frame.paragraphs[0].text = "↓"
    a_down_l.text_frame.paragraphs[0].font.size = Pt(13)
    a_down_l.text_frame.paragraphs[0].font.color.rgb = ACCENT_CYAN

    a_down_r = slide.shapes.add_textbox(Inches(8.3), Inches(5.34), Inches(0.7), Inches(0.28))
    a_down_r.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    a_down_r.text_frame.paragraphs[0].text = "↓"
    a_down_r.text_frame.paragraphs[0].font.size = Pt(13)
    a_down_r.text_frame.paragraphs[0].font.color.rgb = ACCENT_TEAL

    # Level 4: Web Dashboard (Bottom)
    add_card(slide, Inches(0.8), Inches(5.66), Inches(11.733), Inches(0.88), bg_color=BG_CARD, border_color=BORDER_CYAN, border_width=1)
    b_dash = slide.shapes.add_textbox(Inches(1.0), Inches(5.75), Inches(11.333), Inches(0.7))
    tfd = b_dash.text_frame
    tfd.word_wrap = True
    tfd.margin_left = tfd.margin_right = tfd.margin_top = tfd.margin_bottom = 0
    pd1 = tfd.paragraphs[0]
    pd1.alignment = PP_ALIGN.CENTER
    pd1.text = "USER PRESENTATION LAYER (Next.js 15 Web Application)"
    pd1.font.name = FONT_MAIN
    pd1.font.size = Pt(11)
    pd1.font.bold = True
    pd1.font.color.rgb = ACCENT_CYAN
    pd2 = tfd.add_paragraph()
    pd2.alignment = PP_ALIGN.CENTER
    pd2.text = "Interactive Stock Search  •  Multi-Model Forecast Charts  •  Decision Confidence  •  Portfolio & Price Alerts"
    pd2.font.name = FONT_MAIN
    pd2.font.size = Pt(9)
    pd2.font.color.rgb = TEXT_WHITE
    pd2.space_before = Pt(2)


def build_slide_12(prs):
    """SLIDE 12 — WORKING OF THE MODELS (2-column layout explaining 6 models)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Working of the Models", "Working of the Integrated Models", "Core functionality and predictive roles of the six machine learning algorithms")
    add_footer(slide, 12)

    # 6 models divided into 2 columns
    left_models = [
        ("LSTM (Deep Learning)",
         "Captures long-term sequential dependencies and non-linear temporal patterns from multi-year historical price series.",
         ACCENT_CYAN),
        ("ARIMA (Statistical Time Series)",
         "Models stationary time-series behaviour, linear autocorrelations, and short-term trends to provide a statistical baseline.",
         ACCENT_TEAL),
        ("Prophet (Additive Regression)",
         "Decomposes stock price movements into overall growth trends, multiple seasonal cycles, and market calendar effects.",
         ACCENT_BLUE)
    ]

    right_models = [
        ("Random Forest (Ensemble Classifier)",
         "Builds a diverse forest of decision trees over technical indicators to classify likely upward vs downward price movement.",
         ACCENT_CYAN),
        ("XGBoost (Gradient Boosted Trees)",
         "Sequentially optimizes gradient boosted decision trees to output highly calibrated directional movement probabilities.",
         ACCENT_TEAL),
        ("FinBERT (Financial Transformer NLP)",
         "Employs a specialized BERT model pre-trained on corporate filings to extract nuanced financial sentiment from news.",
         ACCENT_BLUE)
    ]

    col_w = Inches(5.72)
    card_h = Inches(1.3)
    start_y = Inches(1.55)
    gap_y = Inches(0.18)

    # Left Column
    for i, (title, desc, color) in enumerate(left_models):
        top = start_y + i * (card_h + gap_y)
        add_card(slide, Inches(0.8), top, col_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), top, Inches(0.08), card_h)
        strip.fill.solid()
        strip.fill.fore_color.rgb = color
        strip.line.color.rgb = color

        t_box = slide.shapes.add_textbox(Inches(1.05), top + Inches(0.16), col_w - Inches(0.35), card_h - Inches(0.32))
        tf = t_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(11.5)
        p1.font.bold = True
        p1.font.color.rgb = color

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = TEXT_PRIMARY
        p2.space_before = Pt(4)

    # Right Column
    for i, (title, desc, color) in enumerate(right_models):
        top = start_y + i * (card_h + gap_y)
        add_card(slide, Inches(6.813), top, col_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.813), top, Inches(0.08), card_h)
        strip.fill.solid()
        strip.fill.fore_color.rgb = color
        strip.line.color.rgb = color

        t_box = slide.shapes.add_textbox(Inches(7.063), top + Inches(0.16), col_w - Inches(0.35), card_h - Inches(0.32))
        tf = t_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(11.5)
        p1.font.bold = True
        p1.font.color.rgb = color

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = TEXT_PRIMARY
        p2.space_before = Pt(4)

    # Bottom Takeaway Note
    bot_card = add_card(slide, Inches(0.8), Inches(5.95), Inches(11.733), Inches(0.68), bg_color=BG_CARD_LIGHT, border_color=BORDER_CYAN, border_width=1)
    b_bot = slide.shapes.add_textbox(Inches(1.0), Inches(6.05), Inches(11.333), Inches(0.5))
    tf_b = b_bot.text_frame
    tf_b.word_wrap = True
    tf_b.margin_left = tf_b.margin_right = tf_b.margin_top = tf_b.margin_bottom = 0
    pb = tf_b.paragraphs[0]
    pb.alignment = PP_ALIGN.CENTER
    pb.text = '"Each model provides an individual signal that is combined by the Decision Engine."'
    pb.font.name = FONT_MAIN
    pb.font.size = Pt(11)
    pb.font.bold = True
    pb.font.color.rgb = TEXT_WHITE


def build_slide_13(prs):
    """SLIDE 13 — DECISION ENGINE + SHAP (Split slide: Weights/Thresholds on left, SHAP on right)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Decision Engine & SHAP", "Decision Engine & SHAP Explainability", "Calibrated multi-model weighting and transparent feature impact attribution")
    add_footer(slide, 13)

    card_w = Inches(5.72)
    card_h = Inches(5.15)
    card_y = Inches(1.55)

    # LEFT HALF: DECISION ENGINE
    add_card(slide, Inches(0.8), card_y, card_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

    l_box = slide.shapes.add_textbox(Inches(1.05), card_y + Inches(0.18), card_w - Inches(0.5), card_h - Inches(0.35))
    tf_l = l_box.text_frame
    tf_l.word_wrap = True
    tf_l.margin_left = tf_l.margin_right = tf_l.margin_top = tf_l.margin_bottom = 0

    pl1 = tf_l.paragraphs[0]
    pl1.text = "DECISION ENGINE: WEIGHTED VOTING"
    pl1.font.name = FONT_MAIN
    pl1.font.size = Pt(11.5)
    pl1.font.bold = True
    pl1.font.color.rgb = ACCENT_CYAN

    # Model Weights Table
    weights = [
        ("Random Forest (Ensemble)", "22%", ACCENT_TEAL),
        ("XGBoost (Classifier)", "22%", ACCENT_TEAL),
        ("LSTM (Sequential DL)", "20%", ACCENT_CYAN),
        ("Prophet (Trend/Seasonality)", "14%", ACCENT_BLUE),
        ("ARIMA (Statistical Baseline)", "12%", ACCENT_BLUE),
        ("FinBERT (News Sentiment)", "10%", ACCENT_CYAN)
    ]

    for m_name, w_val, w_col in weights:
        p = tf_l.add_paragraph()
        p.text = f"•  {m_name}: "
        p.font.name = FONT_MAIN
        p.font.size = Pt(9.5)
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(3)

        run = p.add_run()
        run.text = f"{w_val}"
        run.font.bold = True
        run.font.color.rgb = w_col

    # Aggregation Formula Box
    p_agg = tf_l.add_paragraph()
    p_agg.text = "Composite Score = Σ (Weight_i × Signal_i)  ∈  [-1.0, +1.0]"
    p_agg.font.name = FONT_MAIN
    p_agg.font.size = Pt(9.5)
    p_agg.font.bold = True
    p_agg.font.color.rgb = ACCENT_TEAL
    p_agg.space_before = Pt(8)

    # Thresholds Header
    p_th = tf_l.add_paragraph()
    p_th.text = "RECOMMENDATION THRESHOLDS:"
    p_th.font.name = FONT_MAIN
    p_th.font.size = Pt(10)
    p_th.font.bold = True
    p_th.font.color.rgb = ACCENT_CYAN
    p_th.space_before = Pt(8)

    # Threshold Visual Badges
    th_y = card_y + Inches(3.68)
    th_h = Inches(0.4)
    th_w = card_w - Inches(0.5)

    badge_data = [
        ("BUY", "Score > +0.15", RGBColor(6, 78, 59), RGBColor(52, 211, 153), "Bullish Consensus"),
        ("HOLD", "-0.15 ≤ Score ≤ +0.15", RGBColor(120, 53, 15), RGBColor(251, 191, 36), "Neutral / Inconclusive"),
        ("SELL", "Score < -0.15", RGBColor(127, 29, 29), RGBColor(248, 113, 113), "Bearish Signal")
    ]

    for i, (action, condition, bg_col, txt_col, desc) in enumerate(badge_data):
        by = th_y + i * (th_h + Inches(0.08))
        add_card(slide, Inches(1.05), by, th_w, th_h, bg_color=bg_col, border_color=txt_col, border_width=1)
        b_tb = slide.shapes.add_textbox(Inches(1.15), by + Inches(0.07), th_w - Inches(0.2), th_h - Inches(0.14))
        btf = b_tb.text_frame
        btf.word_wrap = True
        btf.margin_left = btf.margin_right = btf.margin_top = btf.margin_bottom = 0
        bp = btf.paragraphs[0]
        bp.text = f"{action}  |  {condition}  →  {desc}"
        bp.font.name = FONT_MAIN
        bp.font.size = Pt(8.5)
        bp.font.bold = True
        bp.font.color.rgb = txt_col

    # RIGHT HALF: SHAP EXPLAINABILITY
    add_card(slide, Inches(6.813), card_y, card_w, card_h, bg_color=BG_CARD_LIGHT, border_color=BORDER_SLATE)

    r_box = slide.shapes.add_textbox(Inches(7.063), card_y + Inches(0.18), card_w - Inches(0.5), card_h - Inches(0.35))
    tf_r = r_box.text_frame
    tf_r.word_wrap = True
    tf_r.margin_left = tf_r.margin_right = tf_r.margin_top = tf_r.margin_bottom = 0

    pr1 = tf_r.paragraphs[0]
    pr1.text = "SHAP EXPLAINABILITY (TRANSPARENT AI)"
    pr1.font.name = FONT_MAIN
    pr1.font.size = Pt(11.5)
    pr1.font.bold = True
    pr1.font.color.rgb = ACCENT_TEAL

    pr_desc = tf_r.add_paragraph()
    pr_desc.text = '"SHAP helps identify which input features contributed positively or negatively to the model output."'
    pr_desc.font.name = FONT_MAIN
    pr_desc.font.size = Pt(10)
    pr_desc.font.bold = True
    pr_desc.font.color.rgb = TEXT_WHITE
    pr_desc.space_before = Pt(4)

    # Attribution Chain Box
    pr_chain = tf_r.add_paragraph()
    pr_chain.text = "Attribution Flow: Prediction  →  SHAP Engine  →  Feature Impacts  →  User Rationale"
    pr_chain.font.name = FONT_MAIN
    pr_chain.font.size = Pt(8.5)
    pr_chain.font.color.rgb = ACCENT_CYAN
    pr_chain.space_before = Pt(8)

    # Feature Importance Illustration Cards
    feat_samples = [
        ("RSI Momentum (+0.24)", "Oversold rebound indicated buying pressure", ACCENT_TEAL),
        ("MACD Histogram (+0.18)", "Bullish signal crossover reinforced upward trend", ACCENT_TEAL),
        ("FinBERT Sentiment (+0.15)", "Positive quarterly revenue reports boosted confidence", ACCENT_CYAN),
        ("Moving Average 50D (-0.08)", "Resistance near 50-day SMA slightly limited momentum", ACCENT_AMBER)
    ]

    for fname, fdesc, fcol in feat_samples:
        p = tf_r.add_paragraph()
        p.text = f"•  {fname}: "
        p.font.name = FONT_MAIN
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = fcol
        p.space_before = Pt(6)

        run = p.add_run()
        run.text = fdesc
        run.font.bold = False
        run.font.color.rgb = TEXT_PRIMARY

    # Final Academic Takeaway
    p_take = tf_r.add_paragraph()
    p_take.text = "Key Benefit: Completely demystifies 'black box' machine learning, allowing examiners and investors to verify WHY a trade is advised."
    p_take.font.name = FONT_MAIN
    p_take.font.size = Pt(9)
    p_take.font.color.rgb = TEXT_MUTED
    p_take.space_before = Pt(12)


def build_slide_14(prs):
    """SLIDE 14 — TEST CASES / TESTING (Structured academic table)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Testing & Validation", "Test Cases & System Verification", "Academic verification of end-to-end integration and functionality")
    add_footer(slide, 14)

    rows = 9
    cols = 5
    top = Inches(1.52)
    left = Inches(0.8)
    width = Inches(11.733)
    height = Inches(4.5)

    table_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table

    # Column widths
    table.columns[0].width = Inches(1.8)   # Test Case
    table.columns[1].width = Inches(2.2)   # Input
    table.columns[2].width = Inches(3.2)   # Expected Result
    table.columns[3].width = Inches(3.333) # Actual Result
    table.columns[4].width = Inches(1.2)   # Status

    headers = ["Test Case", "Input", "Expected Result", "Actual Result", "Status"]
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = BG_CARD_LIGHT
        cell.text_frame.margin_left = Inches(0.08)
        cell.text_frame.margin_right = Inches(0.08)
        cell.text_frame.margin_top = Inches(0.06)
        cell.text_frame.margin_bottom = Inches(0.06)
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = FONT_MAIN
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = ACCENT_CYAN

    # 8 Academic Test Cases
    test_cases = [
        ("User Login", "Valid user credentials", "JWT authentication & dashboard access", "Authenticated session loaded correctly", "Passed"),
        ("Stock Search", "Symbol: RELIANCE.NS", "Stock profile and historical data returned", "Retrieved verified company profile", "Passed"),
        ("Real Market Data", "Valid ticker (AAPL)", "Real OHLCV price series loaded", "Real prices fetched via Yahoo Finance", "Passed"),
        ("Multi-Model Prediction", "AAPL ticker request", "Six individual model outputs generated", "All 6 models computed valid signals", "Passed"),
        ("Decision Engine", "Aggregated model outputs", "Consensus BUY / HOLD / SELL recommendation", "Synthesized signal with confidence score", "Passed"),
        ("SHAP Explainability", "Model prediction vector", "Feature contribution rankings generated", "Quantified positive/negative factor impacts", "Passed"),
        ("Price Alert Trigger", "Target price condition met", "Automated alert notification generated", "In-app alert notification fired & logged", "Passed"),
        ("User Data Isolation", "User B accessing User A data", "Access denied (403 Forbidden)", "Strict row-level user data isolation verified", "Passed")
    ]

    for i, row in enumerate(test_cases):
        for j, val in enumerate(row):
            cell = table.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = BG_CARD if i % 2 == 0 else BG_CARD_ALT
            cell.text_frame.margin_left = Inches(0.08)
            cell.text_frame.margin_right = Inches(0.08)
            cell.text_frame.margin_top = Inches(0.05)
            cell.text_frame.margin_bottom = Inches(0.05)
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_MAIN
            p.font.size = Pt(8.5)
            if j == 0:
                p.font.bold = True
                p.font.color.rgb = TEXT_WHITE
            elif j == 4:
                p.alignment = PP_ALIGN.CENTER
                p.font.bold = True
                p.font.color.rgb = STATUS_GREEN_TXT
            else:
                p.font.color.rgb = TEXT_PRIMARY

    # Bottom Verified Note
    note_box = slide.shapes.add_textbox(Inches(0.8), Inches(6.12), Inches(11.733), Inches(0.6))
    tf_n = note_box.text_frame
    tf_n.word_wrap = True
    tf_n.margin_left = tf_n.margin_right = tf_n.margin_top = tf_n.margin_bottom = 0
    pn = tf_n.paragraphs[0]
    pn.alignment = PP_ALIGN.CENTER
    pn.text = "Note: Critical live integration and end-to-end validation checkpoints were successfully verified."
    pn.font.name = FONT_MAIN
    pn.font.size = Pt(10)
    pn.font.bold = True
    pn.font.color.rgb = ACCENT_TEAL


def build_slide_15(prs):
    """SLIDE 15 — RESULTS / OUTPUT (Actual INVEST IQ Screenshots with clean captions)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Results & Output", "System Results & Implementation Output", "Live platform demonstrations showing actual INVEST IQ operational screens")
    add_footer(slide, 15)

    # 3 Real Screenshots arranged side-by-side
    card_w = Inches(3.72)
    card_h = Inches(4.35)
    start_x = Inches(0.8)
    gap_x = Inches(0.28)
    top_y = Inches(1.52)

    screens = [
        ("Next.js Web Dashboard",
         SCREEN_NEXTJS_UI if os.path.exists(SCREEN_NEXTJS_UI) else SCREEN_NEXTJS_FULL,
         "Interactive Web UI: Market overview, live stock search, price charts, portfolio metrics & alerts",
         ACCENT_CYAN),

        ("FastAPI AI Microservice",
         SCREEN_SWAGGER,
         "Swagger API Docs: Multi-model prediction endpoints, sentiment scoring, and model health diagnostics",
         ACCENT_TEAL),

        ("Decision Engine & SHAP Output",
         SCREEN_AAPL_PRED,
         "Real AAPL Inference: 6-model predictions, synthesized BUY signal, and Decision Confidence metric",
         ACCENT_BLUE)
    ]

    for i, (title, img_path, caption, color) in enumerate(screens):
        left = start_x + i * (card_w + gap_x)
        add_card(slide, left, top_y, card_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        # Title Tag
        add_badge(slide, left + Inches(0.15), top_y + Inches(0.12), card_w - Inches(0.3), Inches(0.3),
                  title, BG_CARD_LIGHT, color, font_size=Pt(9))

        # Screenshot Image
        if os.path.exists(img_path):
            try:
                slide.shapes.add_picture(img_path, left + Inches(0.15), top_y + Inches(0.5), card_w - Inches(0.3), Inches(2.45))
            except Exception:
                pass

        # Caption text
        c_box = slide.shapes.add_textbox(left + Inches(0.15), top_y + Inches(3.05), card_w - Inches(0.3), Inches(1.15))
        tf = c_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = caption
        p.font.name = FONT_MAIN
        p.font.size = Pt(8.5)
        p.font.color.rgb = TEXT_PRIMARY

    # Bottom Summary Banner
    bot_card = add_card(slide, Inches(0.8), Inches(6.02), Inches(11.733), Inches(0.72), bg_color=BG_CARD_LIGHT, border_color=BORDER_CYAN, border_width=1)
    b_bot = slide.shapes.add_textbox(Inches(1.0), Inches(6.12), Inches(11.333), Inches(0.52))
    tf_b = b_bot.text_frame
    tf_b.word_wrap = True
    tf_b.margin_left = tf_b.margin_right = tf_b.margin_top = tf_b.margin_bottom = 0
    pb1 = tf_b.paragraphs[0]
    pb1.alignment = PP_ALIGN.CENTER
    pb1.text = "Real market data  →  AI models  →  Decision Engine  →  Explainable output"
    pb1.font.name = FONT_MAIN
    pb1.font.size = Pt(11)
    pb1.font.bold = True
    pb1.font.color.rgb = ACCENT_CYAN

    pb2 = tf_b.add_paragraph()
    pb2.alignment = PP_ALIGN.CENTER
    pb2.text = "Evaluation Metric: Reported as 'Decision Confidence' (strictly avoiding speculative 'Prediction Accuracy' claims)."
    pb2.font.name = FONT_MAIN
    pb2.font.size = Pt(8.5)
    pb2.font.color.rgb = TEXT_MUTED
    pb2.space_before = Pt(2)


def build_slide_16(prs):
    """SLIDE 16 — CONCLUSION (Clean summary of achievements)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Conclusion", "Project Conclusion", "Summary of completed engineering achievements and project contributions")
    add_footer(slide, 16)

    # 8 Completed Integrations arranged in 2 columns
    points = [
        ("Real Market Ingestion", "Successfully connects to financial APIs to fetch live OHLCV price histories and quotes without synthetic data.", ACCENT_CYAN),
        ("Hybrid Multi-Model Analytics", "Combines LSTM, ARIMA, Prophet, Random Forest, and XGBoost into an ensemble prediction pipeline.", ACCENT_TEAL),
        ("Financial Sentiment via FinBERT", "Applies a domain-adapted transformer model to classify financial news sentiment into actionable scores.", ACCENT_BLUE),
        ("Weighted Decision Engine", "Synthesizes multi-model signals into definitive BUY, HOLD, or SELL recommendations with confidence.", ACCENT_CYAN),
        ("Explainable AI (SHAP)", "Provides transparent feature contribution values to eliminate black-box opacity and justify decisions.", ACCENT_TEAL),
        ("Portfolio Intelligence", "Enables retail users to track asset distributions, position weights, and personalized risk profiles.", ACCENT_BLUE),
        ("Automated Price Alerts", "Monitors price thresholds in real time and automatically dispatches in-app notifications.", ACCENT_CYAN),
        ("Interactive Web UI", "Delivers an accessible, modern dashboard with responsive charts built using Next.js 15 and FastAPI.", ACCENT_TEAL)
    ]

    col_w = Inches(5.72)
    card_h = Inches(0.95)
    start_y = Inches(1.55)
    gap_y = Inches(0.12)

    for i, (title, desc, color) in enumerate(points):
        col_idx = i // 4
        row_idx = i % 4
        left = Inches(0.8) if col_idx == 0 else Inches(6.813)
        top = start_y + row_idx * (card_h + gap_y)

        add_card(slide, left, top, col_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, Inches(0.08), card_h)
        strip.fill.solid()
        strip.fill.fore_color.rgb = color
        strip.line.color.rgb = color

        t_box = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.1), col_w - Inches(0.35), card_h - Inches(0.2))
        tf = t_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(10.5)
        p1.font.bold = True
        p1.font.color.rgb = color

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(8.5)
        p2.font.color.rgb = TEXT_PRIMARY
        p2.space_before = Pt(2)

    # Final Academic Statement
    stmt_card = add_card(slide, Inches(0.8), Inches(5.95), Inches(11.733), Inches(0.78), bg_color=BG_CARD_LIGHT, border_color=BORDER_CYAN, border_width=1)
    b_stmt = slide.shapes.add_textbox(Inches(1.0), Inches(6.05), Inches(11.333), Inches(0.58))
    tf_s = b_stmt.text_frame
    tf_s.word_wrap = True
    tf_s.margin_left = tf_s.margin_right = tf_s.margin_top = tf_s.margin_bottom = 0

    ps = tf_s.paragraphs[0]
    ps.alignment = PP_ALIGN.CENTER
    ps.text = '"The system provides a unified and explainable platform for stock-market analysis and investment decision support."'
    ps.font.name = FONT_MAIN
    ps.font.size = Pt(11.5)
    ps.font.bold = True
    ps.font.color.rgb = TEXT_WHITE

    ps2 = tf_s.add_paragraph()
    ps2.alignment = PP_ALIGN.CENTER
    ps2.text = "Note: Designed as an analytical decision-support tool; does not claim guaranteed financial returns."
    ps2.font.name = FONT_MAIN
    ps2.font.size = Pt(8.5)
    ps2.font.color.rgb = TEXT_MUTED
    ps2.space_before = Pt(2)


def build_slide_17(prs):
    """SLIDE 17 — FUTURE SCOPE (Clearly labeled as FUTURE WORK)."""
    slide = add_dark_slide(prs)
    add_header(slide, "Future Scope", "Future Scope & Enhancements", "Planned research extensions and architectural roadmap (Future Work)")
    add_footer(slide, 17)

    # 6 Future Work Items arranged in 2 columns
    future_items = [
        ("Extended Multi-Regime Validation",
         "Conducting systematic backtesting across severe bear markets, geopolitical crises, and high-volatility regimes.",
         ACCENT_CYAN),
        ("Additional Market-Data Providers",
         "Integrating multi-exchange feeds (NSE real-time tick feeds, Alpha Vantage, Refinitiv) for broader asset coverage.",
         ACCENT_TEAL),
        ("Automated Model Retraining",
         "Implementing automated MLOps pipelines with drift detection to retrain models periodically on fresh data.",
         ACCENT_BLUE),
        ("Enhanced Market-Calendar Support",
         "Modeling Indian market holidays, derivative expiry cycles, and corporate earnings calendars dynamically.",
         ACCENT_CYAN),
        ("Enterprise Container Deployment",
         "Deploying microservices on Kubernetes clusters with distributed caching for ultra-low latency inference at scale.",
         ACCENT_TEAL),
        ("Modern Portfolio Optimization",
         "Integrating Markowitz Efficient Frontier and risk-parity asset allocation models for portfolio management.",
         ACCENT_BLUE)
    ]

    col_w = Inches(5.72)
    card_h = Inches(1.22)
    start_y = Inches(1.55)
    gap_y = Inches(0.18)

    for i, (title, desc, color) in enumerate(future_items):
        col_idx = i // 3
        row_idx = i % 3
        left = Inches(0.8) if col_idx == 0 else Inches(6.813)
        top = start_y + row_idx * (card_h + gap_y)

        add_card(slide, left, top, col_w, card_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

        # Badge: FUTURE WORK
        add_badge(slide, left + Inches(0.18), top + Inches(0.14), Inches(1.2), Inches(0.24),
                  "FUTURE WORK", BG_CARD_LIGHT, color, font_size=Pt(7.5))

        t_box = slide.shapes.add_textbox(left + Inches(0.18), top + Inches(0.42), col_w - Inches(0.36), card_h - Inches(0.5))
        tf = t_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = TEXT_WHITE

        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(9)
        p2.font.color.rgb = TEXT_MUTED
        p2.space_before = Pt(3)

    # Bottom Clarification
    bot_card = add_card(slide, Inches(0.8), Inches(5.95), Inches(11.733), Inches(0.68), bg_color=BG_CARD_LIGHT, border_color=BORDER_TEAL, border_width=1)
    b_bot = slide.shapes.add_textbox(Inches(1.0), Inches(6.05), Inches(11.333), Inches(0.5))
    tf_b = b_bot.text_frame
    tf_b.word_wrap = True
    tf_b.margin_left = tf_b.margin_right = tf_b.margin_top = tf_b.margin_bottom = 0
    pb = tf_b.paragraphs[0]
    pb.alignment = PP_ALIGN.CENTER
    pb.text = "All items listed above represent planned future research extensions and are clearly distinguished from current implementations."
    pb.font.name = FONT_MAIN
    pb.font.size = Pt(9.5)
    pb.font.bold = True
    pb.font.color.rgb = ACCENT_TEAL


def build_slide_18(prs):
    """SLIDE 18 — THANK YOU / QUESTIONS (Academic conclusion & discussion)."""
    slide = add_dark_slide(prs)

    # Top Cyan Line
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.06))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = ACCENT_CYAN
    top_bar.line.color.rgb = ACCENT_CYAN

    # Main Card
    main_w = Inches(11.733)
    main_h = Inches(6.7)
    add_card(slide, Inches(0.8), Inches(0.4), main_w, main_h, bg_color=BG_CARD, border_color=BORDER_SLATE)

    # Mini Logo at top center
    if os.path.exists(LOGO_PATH):
        try:
            slide.shapes.add_picture(LOGO_PATH, Inches(6.066), Inches(0.8), Inches(1.2), Inches(1.2))
        except Exception:
            pass

    # Thank you & Discussion Text
    t_box = slide.shapes.add_textbox(Inches(1.2), Inches(2.1), main_w - Inches(0.8), Inches(1.6))
    tf = t_box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.text = "THANK YOU"
    p1.font.name = FONT_MAIN
    p1.font.size = Pt(40)
    p1.font.bold = True
    p1.font.color.rgb = ACCENT_CYAN

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.text = "Questions & Discussion"
    p2.font.name = FONT_MAIN
    p2.font.size = Pt(16)
    p2.font.color.rgb = ACCENT_TEAL
    p2.space_before = Pt(4)

    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.text = "INVEST IQ: An Intelligent Stock Market Prediction System"
    p3.font.name = FONT_MAIN
    p3.font.size = Pt(12)
    p3.font.bold = True
    p3.font.color.rgb = TEXT_WHITE
    p3.space_before = Pt(8)

    # Bottom Two Info Boxes inside card
    # Left: Team
    b_y = Inches(3.9)
    b_w = Inches(5.2)
    b_h = Inches(2.7)

    add_card(slide, Inches(1.2), b_y, b_w, b_h, bg_color=BG_CARD_LIGHT, border_color=BORDER_SLATE)
    tb_left = slide.shapes.add_textbox(Inches(1.4), b_y + Inches(0.18), b_w - Inches(0.4), b_h - Inches(0.35))
    tfl = tb_left.text_frame
    tfl.word_wrap = True
    tfl.margin_left = tfl.margin_right = tfl.margin_top = tfl.margin_bottom = 0

    pl_h = tfl.paragraphs[0]
    pl_h.text = "PROJECT PRESENTERS"
    pl_h.font.name = FONT_MAIN
    pl_h.font.size = Pt(10.5)
    pl_h.font.bold = True
    pl_h.font.color.rgb = ACCENT_CYAN

    team_members = [
        ("ABHISHEK PATAROT", "1SZ23CI001"),
        ("MD SALMAN A", "1SZ23CI005"),
        ("PRAJWAL A.N", "1SZ23CI006")
    ]
    for name, usn in team_members:
        p = tfl.add_paragraph()
        p.text = f"•  {name}  ({usn})"
        p.font.name = FONT_MAIN
        p.font.size = Pt(10)
        p.font.bold = True
        p.font.color.rgb = TEXT_WHITE
        p.space_before = Pt(5)

    p_btech = tfl.add_paragraph()
    p_btech.text = "BE — Computer Science & Engineering (AIML)"
    p_btech.font.name = FONT_MAIN
    p_btech.font.size = Pt(8.5)
    p_btech.font.color.rgb = TEXT_MUTED
    p_btech.space_before = Pt(8)

    # Right: Institutional / Guide
    add_card(slide, Inches(6.933), b_y, b_w, b_h, bg_color=BG_CARD_LIGHT, border_color=BORDER_SLATE)
    tb_right = slide.shapes.add_textbox(Inches(7.133), b_y + Inches(0.18), b_w - Inches(0.4), b_h - Inches(0.35))
    tfr = tb_right.text_frame
    tfr.word_wrap = True
    tfr.margin_left = tfr.margin_right = tfr.margin_top = tfr.margin_bottom = 0

    pr_h = tfr.paragraphs[0]
    pr_h.text = "PROJECT GUIDANCE"
    pr_h.font.name = FONT_MAIN
    pr_h.font.size = Pt(10.5)
    pr_h.font.bold = True
    pr_h.font.color.rgb = ACCENT_TEAL

    pr_g = tfr.add_paragraph()
    pr_g.text = "Mrs. BHAVYA B P"
    pr_g.font.name = FONT_MAIN
    pr_g.font.size = Pt(11.5)
    pr_g.font.bold = True
    pr_g.font.color.rgb = TEXT_WHITE
    pr_g.space_before = Pt(5)

    pr_des = tfr.add_paragraph()
    pr_des.text = "Assistant Professor, Dept. of CSE / AIML"
    pr_des.font.name = FONT_MAIN
    pr_des.font.size = Pt(9.5)
    pr_des.font.color.rgb = ACCENT_CYAN
    pr_des.space_before = Pt(1)

    pr_inst = tfr.add_paragraph()
    pr_inst.text = "Sampoorna Institute of Technology and Research"
    pr_inst.font.name = FONT_MAIN
    pr_inst.font.size = Pt(9.5)
    pr_inst.font.bold = True
    pr_inst.font.color.rgb = TEXT_PRIMARY
    pr_inst.space_before = Pt(6)

    pr_vtu = tfr.add_paragraph()
    pr_vtu.text = "Affiliated to Visvesvaraya Technological University, Belagavi"
    pr_vtu.font.name = FONT_MAIN
    pr_vtu.font.size = Pt(8.5)
    pr_vtu.font.color.rgb = TEXT_MUTED
    pr_vtu.space_before = Pt(2)


# ==========================================
# MAIN EXECUTION
# ==========================================

def main():
    print("=" * 60)
    print("Building INVEST IQ VTU Major Project Presentation (18 Slides)")
    print("=" * 60)

    prs = create_base_presentation()

    builders = [
        ("Slide 1: Title Page", build_slide_1),
        ("Slide 2: Table of Contents", build_slide_2),
        ("Slide 3: Abstract", build_slide_3),
        ("Slide 4: Introduction", build_slide_4),
        ("Slide 5: Problem Statement", build_slide_5),
        ("Slide 6: Literature Survey", build_slide_6),
        ("Slide 7: Existing System", build_slide_7),
        ("Slide 8: Proposed System", build_slide_8),
        ("Slide 9: Requirements Specification", build_slide_9),
        ("Slide 10: Methodology & Workflow", build_slide_10),
        ("Slide 11: System Architecture", build_slide_11),
        ("Slide 12: Working of the Models", build_slide_12),
        ("Slide 13: Decision Engine & SHAP", build_slide_13),
        ("Slide 14: Test Cases & Testing", build_slide_14),
        ("Slide 15: Results & Output", build_slide_15),
        ("Slide 16: Conclusion", build_slide_16),
        ("Slide 17: Future Scope", build_slide_17),
        ("Slide 18: Thank You & Questions", build_slide_18),
    ]

    for name, builder in builders:
        print(f"Generating {name}...")
        builder(prs)

    output_path = os.path.join(ROOT, "INVEST_IQ_VTU_Major_Project_Presentation.pptx")
    prs.save(output_path)
    print("=" * 60)
    print(f"SUCCESS: Saved 18-slide presentation to:\n{output_path}")
    print("=" * 60)


if __name__ == "__main__":
    main()
