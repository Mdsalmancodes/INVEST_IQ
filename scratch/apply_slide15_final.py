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
backup_path = os.path.join(ROOT, "INVEST_IQ_Internal_1_Presentation.pptx.slide15_backup")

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
ACCENT_PURPLE = RGBColor(129, 140, 248) # #818CF8

TEXT_WHITE = RGBColor(248, 250, 252)    # #F8FAFC
TEXT_PRIMARY = RGBColor(226, 232, 240)  # #E2E8F0
TEXT_MUTED = RGBColor(148, 163, 184)    # #94A3B8

STATUS_GREEN_BG = RGBColor(6, 78, 59)    # #064E3B
STATUS_GREEN_TXT = RGBColor(52, 211, 153)# #34D399

FONT_MAIN = "Segoe UI"

# Screenshot paths
SCREEN_SWAGGER = os.path.join(ROOT, "scratch", "slide15_swagger.png")
SCREEN_INFERENCE = os.path.join(ROOT, "scratch", "slide15_aapl_prediction.png")
SCREEN_NEXTJS_UI = os.path.join(ROOT, "scratch", "slide15_nextjs_ui.png")

# Open presentation
prs = Presentation(pptx_path)
assert len(prs.slides) == 17, f"Expected 17 slides, got {len(prs.slides)}"

# Select Slide 15 (0-indexed: 14)
slide = prs.slides[14]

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
p_sub.text = "Final end-to-end system verification and demonstrable capabilities of INVEST IQ v1"
p_sub.font.name = FONT_MAIN
p_sub.font.size = Pt(11)
p_sub.font.color.rgb = TEXT_MUTED

# Cards layout parameters
card_w = Inches(3.72)
card_h = Inches(4.88)
start_x = Inches(0.8)
gap = Inches(0.28)
top_y = Inches(1.56)

cards_data = [
    {
        "accent": ACCENT_CYAN,
        "caption": "REST API + PostgreSQL + Redis",
        "caption_size": Pt(8),
        "img_path": SCREEN_SWAGGER,
        "title": "FASTAPI CORE API — VERIFIED",
        "desc": "Operational FastAPI core service exposing authentication, market-data, portfolio, transaction, watchlist, alert, and system-health APIs with PostgreSQL and Redis integration."
    },
    {
        "accent": ACCENT_TEAL,
        "caption": "REAL DATA + PRODUCTION MODEL INFERENCE",
        "caption_size": Pt(7.2),
        "img_path": SCREEN_INFERENCE,
        "title": "REAL MARKET DATA + AI INFERENCE",
        "desc": "Real Yahoo Finance OHLCV data is processed through the production AI service using the active LSTM, ARIMA, Random Forest, and XGBoost models. The Decision Engine generates the final BUY / HOLD / SELL advisory signal."
    },
    {
        "accent": ACCENT_PURPLE,
        "caption": "NEXT.JS 15 + INTERACTIVE MARKET ANALYTICS",
        "caption_size": Pt(7.2),
        "img_path": SCREEN_NEXTJS_UI,
        "title": "INVEST IQ WEB UI — LIVE MARKET DASHBOARD",
        "desc": "Next.js 15 web application provides interactive market discovery, real-time-style candlestick visualization, AI insights, portfolios, watchlists, alerts, notifications, and explainable investment decision support."
    }
]

for idx, c in enumerate(cards_data):
    cx = start_x + idx * (card_w + gap)
    
    # Outer card container
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, top_y, card_w, card_h)
    card.fill.solid()
    card.fill.fore_color.rgb = BG_CARD
    card.line.color.rgb = c["accent"]
    card.line.width = Pt(1.5)
    
    # Top Badges Row: Left = Small Caption Badge, Right = VERIFIED Status Badge
    badge_y = top_y + Inches(0.12)
    badge_h = Inches(0.26)
    pad_x = Inches(0.16)
    inner_w = card_w - (pad_x * 2)
    
    status_w = Inches(0.86)
    gap_badge = Inches(0.08)
    caption_w = inner_w - status_w - gap_badge
    
    # Caption badge (Left)
    b_cap = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx + pad_x, badge_y, caption_w, badge_h)
    b_cap.fill.solid()
    b_cap.fill.fore_color.rgb = BG_CARD_LIGHT
    b_cap.line.color.rgb = BORDER_SLATE
    b_cap.line.width = Pt(0.75)
    tf_cap = b_cap.text_frame
    tf_cap.word_wrap = False
    tf_cap.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_cap.margin_left = tf_cap.margin_right = tf_cap.margin_top = tf_cap.margin_bottom = 0
    p_cap = tf_cap.paragraphs[0]
    p_cap.text = c["caption"]
    p_cap.alignment = PP_ALIGN.CENTER
    p_cap.font.name = FONT_MAIN
    p_cap.font.size = c["caption_size"]
    p_cap.font.bold = True
    p_cap.font.color.rgb = c["accent"]
    
    # Verified badge (Right)
    b_ver = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx + pad_x + caption_w + gap_badge, badge_y, status_w, badge_h)
    b_ver.fill.solid()
    b_ver.fill.fore_color.rgb = STATUS_GREEN_BG
    b_ver.line.color.rgb = STATUS_GREEN_BG
    b_ver.line.width = Pt(0)
    tf_ver = b_ver.text_frame
    tf_ver.word_wrap = False
    tf_ver.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_ver.margin_left = tf_ver.margin_right = tf_ver.margin_top = tf_ver.margin_bottom = 0
    p_ver = tf_ver.paragraphs[0]
    p_ver.text = "VERIFIED"
    p_ver.alignment = PP_ALIGN.CENTER
    p_ver.font.name = FONT_MAIN
    p_ver.font.size = Pt(7.5)
    p_ver.font.bold = True
    p_ver.font.color.rgb = STATUS_GREEN_TXT
    
    # Viewport screenshot
    vp_y = top_y + Inches(0.45)
    vp_w = inner_w
    vp_h = Inches(2.68)
    if os.path.exists(c["img_path"]):
        slide.shapes.add_picture(c["img_path"], cx + pad_x, vp_y, vp_w, vp_h)
        
    # Card Title Box
    title_y = vp_y + vp_h + Inches(0.10)
    t_box = slide.shapes.add_textbox(cx + pad_x, title_y, inner_w, Inches(0.32))
    tf_t = t_box.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_right = tf_t.margin_top = tf_t.margin_bottom = 0
    p_t = tf_t.paragraphs[0]
    p_t.text = c["title"]
    p_t.font.name = FONT_MAIN
    p_t.font.size = Pt(9.5)
    p_t.font.bold = True
    p_t.font.color.rgb = TEXT_WHITE
    
    # Card Description Box
    desc_y = title_y + Inches(0.30)
    d_box = slide.shapes.add_textbox(cx + pad_x, desc_y, inner_w, Inches(1.22))
    tf_d = d_box.text_frame
    tf_d.word_wrap = True
    tf_d.margin_left = tf_d.margin_right = tf_d.margin_top = tf_d.margin_bottom = 0
    p_d = tf_d.paragraphs[0]
    p_d.text = c["desc"]
    p_d.font.name = FONT_MAIN
    p_d.font.size = Pt(8.2)
    p_d.font.color.rgb = TEXT_MUTED
    p_d.space_before = Pt(2)

# Small verification footer banner near bottom of cards
total_width = (card_w * 3) + (gap * 2)
foot_y = top_y + card_h + Inches(0.08)
foot_h = Inches(0.26)

foot_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, start_x, foot_y, total_width, foot_h)
foot_shape.fill.solid()
foot_shape.fill.fore_color.rgb = BG_CARD_DARK
foot_shape.line.color.rgb = BORDER_SLATE
foot_shape.line.width = Pt(1)

tf_foot = foot_shape.text_frame
tf_foot.word_wrap = False
tf_foot.vertical_anchor = MSO_ANCHOR.MIDDLE
tf_foot.margin_left = tf_foot.margin_right = tf_foot.margin_top = tf_foot.margin_bottom = 0

p_foot = tf_foot.paragraphs[0]
p_foot.alignment = PP_ALIGN.CENTER

r_lbl = p_foot.add_run()
r_lbl.text = "5 benchmark assets verified:   "
r_lbl.font.name = FONT_MAIN
r_lbl.font.size = Pt(8.5)
r_lbl.font.bold = True
r_lbl.font.color.rgb = ACCENT_CYAN

assets = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]
for i, asset in enumerate(assets):
    r_a = p_foot.add_run()
    r_a.text = asset
    r_a.font.name = FONT_MAIN
    r_a.font.size = Pt(8.5)
    r_a.font.bold = True
    r_a.font.color.rgb = TEXT_WHITE
    if i < len(assets) - 1:
        r_dot = p_foot.add_run()
        r_dot.text = "   ·   "
        r_dot.font.name = FONT_MAIN
        r_dot.font.size = Pt(8.5)
        r_dot.font.bold = True
        r_dot.font.color.rgb = ACCENT_CYAN

prs.save(pptx_path)
print(f"Successfully updated Slide 15 in {pptx_path}")
