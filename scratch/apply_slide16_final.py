import os
import shutil
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Paths
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pptx_path = os.path.join(ROOT, "INVEST_IQ_Internal_1_Presentation.pptx")
backup_path = os.path.join(ROOT, "INVEST_IQ_Internal_1_Presentation.pptx.slide16_backup")

# 1. Create backup
shutil.copyfile(pptx_path, backup_path)
print(f"Created backup at {backup_path}")

# Colors
BG_CARD = RGBColor(11, 19, 32)          # #0B1320
BG_CARD_LIGHT = RGBColor(18, 30, 50)    # #121E32
BG_CARD_DARK = RGBColor(8, 14, 24)       # #080E18

BORDER_SLATE = RGBColor(28, 44, 70)     # #1C2C46
ACCENT_CYAN = RGBColor(0, 240, 255)     # #00F0FF
ACCENT_TEAL = RGBColor(0, 255, 194)     # #00FFC2
ACCENT_BLUE = RGBColor(56, 189, 248)    # #38BDF8
ACCENT_PURPLE = RGBColor(129, 140, 248) # #818CF8

TEXT_WHITE = RGBColor(248, 250, 252)    # #F8FAFC
TEXT_PRIMARY = RGBColor(226, 232, 240)  # #E2E8F0
TEXT_MUTED = RGBColor(148, 163, 184)    # #94A3B8

STATUS_GREEN_BG = RGBColor(6, 78, 59)    # #064E3B
STATUS_GREEN_TXT = RGBColor(52, 211, 153)# #34D399
STATUS_BLUE_BG = RGBColor(23, 37, 84)    # #172554
STATUS_BLUE_TXT = RGBColor(96, 165, 250) # #60A5FA

FONT_MAIN = "Segoe UI"

# Open presentation
prs = Presentation(pptx_path)
assert len(prs.slides) == 17, f"Expected 17 slides, got {len(prs.slides)}"

# Select Slide 16 (0-indexed: 15)
slide = prs.slides[15]

# Keep base template shapes 0 to 9, remove slide content shapes >= 10
shapes_to_delete = []
for idx in range(10, len(slide.shapes)):
    shapes_to_delete.append(slide.shapes[idx])

for s in shapes_to_delete:
    sp = s._element
    sp.getparent().remove(sp)

# Update Subtitle (Shape 4: TextBox 5)
subtitle_shape = slide.shapes[4]
subtitle_tf = subtitle_shape.text_frame
subtitle_tf.clear()
p_sub = subtitle_tf.paragraphs[0]
p_sub.text = "Final project status, research conclusion, and potential future extensions"
p_sub.font.name = FONT_MAIN
p_sub.font.size = Pt(11)
p_sub.font.color.rgb = TEXT_MUTED

# Cards layout parameters
card_w = Inches(3.72)
card_h = Inches(4.70)
start_x = Inches(0.8)
gap = Inches(0.28)
top_y = Inches(1.54)

cards_data = [
    {
        "accent": ACCENT_CYAN,
        "badge_bg": STATUS_GREEN_BG,
        "badge_txt": STATUS_GREEN_TXT,
        "badge_border": STATUS_GREEN_TXT,
        "badge_label": "PROJECT STATUS: COMPLETE   •   COMPLETE / VERIFIED",
        "title": "INVEST IQ v1 — VERIFIED",
        "lead": "The INVEST IQ v1 platform is complete, tested, and ready for academic demonstration and deployment evaluation.",
        "bottom_chip": "COMPLETE / VERIFIED  •  1,143 / 1,143 TESTS PASS",
        "chip_bg": STATUS_GREEN_BG,
        "chip_txt": STATUS_GREEN_TXT,
        "chip_border": STATUS_GREEN_TXT,
        "bullet_space": Pt(5.0),
        "bullet_font": Pt(8.0),
        "bullets": [
            "Real Yahoo Finance market-data integration",
            "Hybrid ML inference using LSTM, ARIMA, Random Forest, and XGBoost",
            "Production Decision Engine with BUY / HOLD / SELL output",
            "FastAPI backend with PostgreSQL and Redis",
            "Next.js 15 interactive investment dashboard",
            "Portfolio, transaction, watchlist, and alert management",
            "Model freshness and drift monitoring",
            "SHAP-based explainability",
            "1,143 automated tests passed with 0 failures"
        ]
    },
    {
        "accent": ACCENT_TEAL,
        "badge_bg": STATUS_GREEN_BG,
        "badge_txt": STATUS_GREEN_TXT,
        "badge_border": ACCENT_TEAL,
        "badge_label": "ML RESEARCH: COMPLETE   •   SCIENTIFIC VALIDATION",
        "title": "SCIENTIFIC VALIDATION CONCLUDED",
        "lead": "The research program established a mathematically consistent separation between directional classification and continuous return forecasting.",
        "bottom_chip": "RESEARCH ARCHIVED UNDER data/research/  •  CONCLUDED",
        "chip_bg": STATUS_GREEN_BG,
        "chip_txt": ACCENT_TEAL,
        "chip_border": ACCENT_TEAL,
        "bullet_space": Pt(7.5),
        "bullet_font": Pt(8.2),
        "bullets": [
            "RF + XGBoost provide directional classification signals",
            "LSTM + ARIMA remain continuous return-forecasting models",
            "Non-Negative Platt calibration prevents ranking inversion",
            "Walk-forward validation completed on expanded historical data",
            "Architecture E evaluated in research and shadow mode",
            "Production architecture was deliberately kept unchanged",
            "All research artifacts archived under data/research/"
        ]
    },
    {
        "accent": ACCENT_PURPLE,
        "badge_bg": STATUS_BLUE_BG,
        "badge_txt": STATUS_BLUE_TXT,
        "badge_border": ACCENT_PURPLE,
        "badge_label": "FUTURE EXTENSIONS   •   POST-v1 ROADMAP",
        "title": "NEXT RESEARCH & INDUSTRY OPPORTUNITIES",
        "lead": "Future improvements may include:",
        "bottom_chip": "FUTURE OPPORTUNITIES  •  POST-v1 AUTHORIZATION",
        "chip_bg": STATUS_BLUE_BG,
        "chip_txt": STATUS_BLUE_TXT,
        "chip_border": ACCENT_PURPLE,
        "bullet_space": Pt(9.5),
        "bullet_font": Pt(8.2),
        "bullets": [
            "Longer live/shadow monitoring",
            "Asset-specific research gating",
            "Expanded multi-year market datasets",
            "Intraday and order-book market features",
            "Deeper financial sentiment integration",
            "Staged production experimentation when authorized"
        ]
    }
]

for idx, c in enumerate(cards_data):
    cx = start_x + idx * (card_w + gap)
    
    # Outer Card Container
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, top_y, card_w, card_h)
    card.fill.solid()
    card.fill.fore_color.rgb = BG_CARD
    card.line.color.rgb = c["accent"]
    card.line.width = Pt(1.5)
    
    pad_x = Inches(0.18)
    inner_w = card_w - (pad_x * 2)
    
    # Top Status Badge
    badge_y = top_y + Inches(0.14)
    badge_h = Inches(0.28)
    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx + pad_x, badge_y, inner_w, badge_h)
    badge.fill.solid()
    badge.fill.fore_color.rgb = c["badge_bg"]
    badge.line.color.rgb = c["badge_border"]
    badge.line.width = Pt(0.75)
    tf_b = badge.text_frame
    tf_b.word_wrap = False
    tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_b.margin_left = tf_b.margin_right = tf_b.margin_top = tf_b.margin_bottom = 0
    p_b = tf_b.paragraphs[0]
    p_b.text = c["badge_label"]
    p_b.alignment = PP_ALIGN.CENTER
    p_b.font.name = FONT_MAIN
    p_b.font.size = Pt(7.8)
    p_b.font.bold = True
    p_b.font.color.rgb = c["badge_txt"]
    
    # Card Title Box
    title_y = badge_y + badge_h + Inches(0.10)
    t_box = slide.shapes.add_textbox(cx + pad_x, title_y, inner_w, Inches(0.32))
    tf_t = t_box.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_right = tf_t.margin_top = tf_t.margin_bottom = 0
    p_t = tf_t.paragraphs[0]
    p_t.text = c["title"]
    p_t.alignment = PP_ALIGN.CENTER
    p_t.font.name = FONT_MAIN
    p_t.font.size = Pt(9.6)
    p_t.font.bold = True
    p_t.font.color.rgb = TEXT_WHITE
    
    # Card Lead Text Box
    lead_y = title_y + Inches(0.30)
    l_box = slide.shapes.add_textbox(cx + pad_x, lead_y, inner_w, Inches(0.56))
    tf_l = l_box.text_frame
    tf_l.word_wrap = True
    tf_l.margin_left = tf_l.margin_right = tf_l.margin_top = tf_l.margin_bottom = 0
    p_l = tf_l.paragraphs[0]
    p_l.text = c["lead"]
    p_l.alignment = PP_ALIGN.LEFT
    p_l.font.name = FONT_MAIN
    p_l.font.size = Pt(8.2)
    p_l.font.color.rgb = TEXT_PRIMARY if idx == 0 else TEXT_MUTED
    
    # Divider line inside card
    div_y = lead_y + Inches(0.56)
    div_line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx + pad_x, div_y, inner_w, Inches(0.012))
    div_line.fill.solid()
    div_line.fill.fore_color.rgb = BORDER_SLATE
    div_line.line.color.rgb = BORDER_SLATE
    
    # Bottom Chip position
    chip_h = Inches(0.24)
    chip_y = top_y + card_h - chip_h - Inches(0.12)
    
    # Bullets Container Box (from div_y to chip_y)
    bullets_y = div_y + Inches(0.08)
    bullets_h = chip_y - bullets_y - Inches(0.06)
    b_box = slide.shapes.add_textbox(cx + pad_x, bullets_y, inner_w, bullets_h)
    tf_bullets = b_box.text_frame
    tf_bullets.word_wrap = True
    tf_bullets.margin_left = tf_bullets.margin_right = tf_bullets.margin_top = tf_bullets.margin_bottom = 0
    
    for b_idx, bullet_text in enumerate(c["bullets"]):
        p_bullet = tf_bullets.paragraphs[0] if b_idx == 0 else tf_bullets.add_paragraph()
        if b_idx > 0:
            p_bullet.space_before = c["bullet_space"]
            
        r_sym = p_bullet.add_run()
        r_sym.text = "•  "
        r_sym.font.name = FONT_MAIN
        r_sym.font.size = c["bullet_font"]
        r_sym.font.bold = True
        r_sym.font.color.rgb = c["accent"]
        
        r_txt = p_bullet.add_run()
        r_txt.text = bullet_text
        r_txt.font.name = FONT_MAIN
        r_txt.font.size = c["bullet_font"]
        r_txt.font.color.rgb = TEXT_PRIMARY

    # Bottom Highlight Chip
    chip_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx + pad_x, chip_y, inner_w, chip_h)
    chip_shape.fill.solid()
    chip_shape.fill.fore_color.rgb = c["chip_bg"]
    chip_shape.line.color.rgb = c["chip_border"]
    chip_shape.line.width = Pt(0.75)
    tf_chip = chip_shape.text_frame
    tf_chip.word_wrap = False
    tf_chip.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_chip.margin_left = tf_chip.margin_right = tf_chip.margin_top = tf_chip.margin_bottom = 0
    p_chip = tf_chip.paragraphs[0]
    p_chip.text = c["bottom_chip"]
    p_chip.alignment = PP_ALIGN.CENTER
    p_chip.font.name = FONT_MAIN
    p_chip.font.size = Pt(7.4)
    p_chip.font.bold = True
    p_chip.font.color.rgb = c["chip_txt"]

# Bottom Conclusion Banner
total_width = (card_w * 3) + (gap * 2)
banner_y = top_y + card_h + Inches(0.08)
banner_h = Inches(0.44)

banner_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, start_x, banner_y, total_width, banner_h)
banner_shape.fill.solid()
banner_shape.fill.fore_color.rgb = BG_CARD_DARK
banner_shape.line.color.rgb = ACCENT_CYAN
banner_shape.line.width = Pt(1)

tf_banner = banner_shape.text_frame
tf_banner.word_wrap = False
tf_banner.vertical_anchor = MSO_ANCHOR.MIDDLE
tf_banner.margin_left = tf_banner.margin_right = tf_banner.margin_top = tf_banner.margin_bottom = 0

# Line 1: Strong conclusion completion claim
p_stat = tf_banner.paragraphs[0]
p_stat.alignment = PP_ALIGN.CENTER
r_c1 = p_stat.add_run()
r_c1.text = "INVEST IQ v1  —  COMPLETE AND READY FOR ACADEMIC DEMONSTRATION"
r_c1.font.name = FONT_MAIN
r_c1.font.size = Pt(8.5)
r_c1.font.bold = True
r_c1.font.color.rgb = STATUS_GREEN_TXT

# Line 2: Pipeline execution flow statement
p_pipe = tf_banner.add_paragraph()
p_pipe.alignment = PP_ALIGN.CENTER
p_pipe.space_before = Pt(2)

stages = [
    "REAL MARKET DATA",
    "HYBRID AI",
    "DECISION ENGINE",
    "EXPLAINABILITY",
    "INVESTMENT DECISION SUPPORT"
]

for s_idx, st in enumerate(stages):
    r_st = p_pipe.add_run()
    r_st.text = st
    r_st.font.name = FONT_MAIN
    r_st.font.size = Pt(8.0)
    r_st.font.bold = True
    r_st.font.color.rgb = TEXT_WHITE
    if s_idx < len(stages) - 1:
        r_arr = p_pipe.add_run()
        r_arr.text = "   →   "
        r_arr.font.name = FONT_MAIN
        r_arr.font.size = Pt(8.0)
        r_arr.font.bold = True
        r_arr.font.color.rgb = ACCENT_CYAN

prs.save(pptx_path)
print(f"Successfully updated Slide 16 in {pptx_path}")
