import shutil
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

src = 'INVEST_IQ_Internal_1_Presentation.pptx'
dst = 'scratch/test_slide10_flow.pptx'
shutil.copyfile(src, dst)

prs = Presentation(dst)
slide = prs.slides[9] # Slide 10

# 1. Update Title (TextBox 3)
tb3 = slide.shapes[2]
tf3 = tb3.text_frame
tf3.clear()
p3 = tf3.paragraphs[0]
r3 = p3.add_run()
r3.text = "SYSTEM ARCHITECTURE & WORKING"
r3.font.name = "Segoe UI"
r3.font.size = Pt(22)
r3.font.bold = True
r3.font.color.rgb = RGBColor(0xF8, 0xFA, 0xFC)

# 2. Update Subtitle (TextBox 5)
tb5 = slide.shapes[4]
tf5 = tb5.text_frame
tf5.clear()
p5 = tf5.paragraphs[0]
r5 = p5.add_run()
r5.text = "Decoupled 3-tier architecture connecting real market data, application services, AI inference, and explainable decision support"
r5.font.name = "Segoe UI"
r5.font.size = Pt(9.5)
r5.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

# Coordinates for 3 Cards
card_top = 1420000
card_h = 3620000
badge_top = 1540000
badge_h = 240000
head_top = 1840000
head_h = 300000
desc_top = 2170000
desc_h = 600000
bullet_top = 2820000
bullet_h = 2150000

# Resize Card 1 Container (shape 10)
c1 = slide.shapes[10]
c1.top = card_top
c1.height = card_h

# Card 1 Badge (shape 11)
b1 = slide.shapes[11]
b1.top = badge_top
b1.height = badge_h
tf12 = b1.text_frame
tf12.clear()
p = tf12.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "TIER 1: CLIENT & PRESENTATION"
r.font.name = "Segoe UI"
r.font.size = Pt(8)
r.font.bold = True
r.font.color.rgb = RGBColor(0x00, 0xF0, 0xFF)

# Card 1 Heading (shape 12)
h1 = slide.shapes[12]
h1.top = head_top
h1.height = head_h
tf13 = h1.text_frame
tf13.clear()
p = tf13.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "NEXT.JS 15 FRONTEND"
r.font.name = "Segoe UI"
r.font.size = Pt(11)
r.font.bold = True
r.font.color.rgb = RGBColor(0xF8, 0xFA, 0xFC)

# Card 1 Desc (shape 13)
d1 = slide.shapes[13]
d1.top = desc_top
d1.height = desc_h
tf14 = d1.text_frame
tf14.clear()
p = tf14.paragraphs[0]
r = p.add_run()
r.text = "Interactive web interface for market discovery, AI insights, portfolio management, watchlists, alerts, and financial analysis."
r.font.name = "Segoe UI"
r.font.size = Pt(8.2)
r.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

# Card 1 Bullets (shape 14)
bl1 = slide.shapes[14]
bl1.top = bullet_top
bl1.height = bullet_h
tf15 = bl1.text_frame
tf15.clear()

tier1_bullets = [
    "Next.js 15 App Router & React 19",
    "Real-time market search and interactive charts",
    "Portfolio, transaction and watchlist management",
    "AI Insights and prediction dashboard",
    "Production build and frontend tests verified"
]

for idx, b in enumerate(tier1_bullets):
    p = tf15.paragraphs[0] if idx == 0 else tf15.add_paragraph()
    p.space_before = Pt(4)
    r = p.add_run()
    r.text = f"\u2022  {b}"
    r.font.name = "Segoe UI"
    r.font.size = Pt(8)
    r.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

p_stat1 = tf15.add_paragraph()
p_stat1.space_before = Pt(8)
r_dot1 = p_stat1.add_run()
r_dot1.text = "\u2022  Status: "
r_dot1.font.name = "Segoe UI"
r_dot1.font.size = Pt(8)
r_dot1.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
r_val1 = p_stat1.add_run()
r_val1.text = "VERIFIED"
r_val1.font.name = "Segoe UI"
r_val1.font.size = Pt(8)
r_val1.font.bold = True
r_val1.font.color.rgb = RGBColor(0x00, 0xFF, 0xC2)


# Resize Card 2 Container (shape 15)
c2 = slide.shapes[15]
c2.top = card_top
c2.height = card_h

# Card 2 Badge (shape 16)
b2 = slide.shapes[16]
b2.top = badge_top
b2.height = badge_h
tf17 = b2.text_frame
tf17.clear()
p = tf17.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "TIER 2: CORE APPLICATION & DATA"
r.font.name = "Segoe UI"
r.font.size = Pt(8)
r.font.bold = True
r.font.color.rgb = RGBColor(0x00, 0xFF, 0xC2)

# Card 2 Heading (shape 17)
h2 = slide.shapes[17]
h2.top = head_top
h2.height = head_h
tf18 = h2.text_frame
tf18.clear()
p = tf18.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "FASTAPI + POSTGRESQL / REDIS"
r.font.name = "Segoe UI"
r.font.size = Pt(11)
r.font.bold = True
r.font.color.rgb = RGBColor(0xF8, 0xFA, 0xFC)

# Card 2 Desc (shape 18)
d2 = slide.shapes[18]
d2.top = desc_top
d2.height = desc_h
tf19 = d2.text_frame
tf19.clear()
p = tf19.paragraphs[0]
r = p.add_run()
r.text = "Core business services manage authentication, market data, portfolios, transactions, alerts, caching, and persistent application state."
r.font.name = "Segoe UI"
r.font.size = Pt(8.2)
r.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

# Card 2 Bullets (shape 19)
bl2 = slide.shapes[19]
bl2.top = bullet_top
bl2.height = bullet_h
tf20 = bl2.text_frame
tf20.clear()

tier2_bullets = [
    "FastAPI REST APIs & Pydantic v2",
    "Real market data ingestion via yfinance",
    "PostgreSQL persistence with SQLAlchemy",
    "Redis caching and token/session management",
    "Portfolio, watchlist and alert services verified"
]

for idx, b in enumerate(tier2_bullets):
    p = tf20.paragraphs[0] if idx == 0 else tf20.add_paragraph()
    p.space_before = Pt(4)
    r = p.add_run()
    r.text = f"\u2022  {b}"
    r.font.name = "Segoe UI"
    r.font.size = Pt(8)
    r.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

p_stat2 = tf20.add_paragraph()
p_stat2.space_before = Pt(8)
r_dot2 = p_stat2.add_run()
r_dot2.text = "\u2022  Status: "
r_dot2.font.name = "Segoe UI"
r_dot2.font.size = Pt(8)
r_dot2.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
r_val2 = p_stat2.add_run()
r_val2.text = "VERIFIED"
r_val2.font.name = "Segoe UI"
r_val2.font.size = Pt(8)
r_val2.font.bold = True
r_val2.font.color.rgb = RGBColor(0x00, 0xFF, 0xC2)


# Resize Card 3 Container (shape 20)
c3 = slide.shapes[20]
c3.top = card_top
c3.height = card_h

# Card 3 Badge (shape 21)
b3 = slide.shapes[21]
b3.top = badge_top
b3.height = badge_h
tf22 = b3.text_frame
tf22.clear()
p = tf22.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "TIER 3: AI INFERENCE & DECISION"
r.font.name = "Segoe UI"
r.font.size = Pt(8)
r.font.bold = True
r.font.color.rgb = RGBColor(0x81, 0x8C, 0xF8)

# Card 3 Heading (shape 22)
h3 = slide.shapes[22]
h3.top = head_top
h3.height = head_h
tf23 = h3.text_frame
tf23.clear()
p = tf23.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "HYBRID ML + DECISION ENGINE + SHAP"
r.font.name = "Segoe UI"
r.font.size = Pt(10)
r.font.bold = True
r.font.color.rgb = RGBColor(0xF8, 0xFA, 0xFC)

# Card 3 Desc (shape 23)
d3 = slide.shapes[23]
d3.top = desc_top
d3.height = desc_h
tf24 = d3.text_frame
tf24.clear()
p = tf24.paragraphs[0]
r = p.add_run()
r.text = "Production AI inference combines complementary time-series and machine-learning models with weighted decision logic and explainability."
r.font.name = "Segoe UI"
r.font.size = Pt(8.2)
r.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

# Card 3 Bullets (shape 24)
bl3 = slide.shapes[24]
bl3.top = bullet_top
bl3.height = bullet_h
tf25 = bl3.text_frame
tf25.clear()

tier3_bullets = [
    "Technical feature engineering and data-quality validation",
    "LSTM + ARIMA continuous return forecasting",
    "Random Forest + XGBoost directional classification",
    "Weighted Decision Engine \u2192 BUY / HOLD / SELL",
    "SHAP TreeExplainer feature attribution",
    "FinBERT auxiliary financial sentiment analysis",
    "Model freshness gate and inference validation"
]

for idx, b in enumerate(tier3_bullets):
    p = tf25.paragraphs[0] if idx == 0 else tf25.add_paragraph()
    p.space_before = Pt(3)
    r = p.add_run()
    r.text = f"\u2022  {b}"
    r.font.name = "Segoe UI"
    r.font.size = Pt(7.8)
    r.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

p_stat3 = tf25.add_paragraph()
p_stat3.space_before = Pt(5)
r_dot3 = p_stat3.add_run()
r_dot3.text = "\u2022  Status: "
r_dot3.font.name = "Segoe UI"
r_dot3.font.size = Pt(7.8)
r_dot3.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
r_val3 = p_stat3.add_run()
r_val3.text = "VERIFIED"
r_val3.font.name = "Segoe UI"
r_val3.font.size = Pt(7.8)
r_val3.font.bold = True
r_val3.font.color.rgb = RGBColor(0x00, 0xFF, 0xC2)


# ----------------- BOTTOM FLOW CONTAINER -----------------
flow_left = 731520
flow_top = 5150000
flow_width = 10716768
flow_height = 1020000

flow_bg = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, flow_left, flow_top, flow_width, flow_height)
flow_bg.fill.solid()
flow_bg.fill.fore_color.rgb = RGBColor(0x0B, 0x13, 0x20)
flow_bg.line.color.rgb = RGBColor(0x1C, 0x2C, 0x46)
flow_bg.line.width = Pt(1)

# Flow Title / Tag
title_box = slide.shapes.add_textbox(flow_left + 140000, flow_top + 60000, 3000000, 200000)
tf = title_box.text_frame
tf.clear()
p = tf.paragraphs[0]
r = p.add_run()
r.text = "PIPELINE WORKING & DECISION FLOW"
r.font.name = "Segoe UI"
r.font.size = Pt(7.5)
r.font.bold = True
r.font.color.rgb = RGBColor(0x00, 0xF0, 0xFF)

# Steps: 6 main blocks
# Total available width = 10716768 - 280000 = 10436768
# 6 blocks + 5 arrows
# Arrow width = 200000 each -> 5 * 200000 = 1000000
# Block width = (10436768 - 1000000) / 6 = 1572794

steps = [
    ("REAL MARKET DATA", "yfinance Live API", RGBColor(0x00, 0xF0, 0xFF)),
    ("FEATURE ENGINEERING", "17 Indicators & Scales", RGBColor(0x00, 0xFF, 0xC2)),
    ("4-MODEL ENSEMBLE", "LSTM \u00b7 ARIMA \u00b7 RF \u00b7 XGB", RGBColor(0x81, 0x8C, 0xF8)),
    ("DECISION ENGINE", "Confidence Weights", RGBColor(0xF5, 0x9E, 0x0B)),
    ("BUY / HOLD / SELL", "Consensus Signal", RGBColor(0x10, 0xB9, 0x81)),
    ("SHAP EXPLAINABILITY", "TreeExplainer Attribution", RGBColor(0x38, 0xBD, 0xF8))
]

box_y = flow_top + 260000
box_h = 660000
arrow_y = flow_top + 450000
cur_x = flow_left + 140000
b_w = 1520000
gap = 200000

for i, (stitle, ssub, clr) in enumerate(steps):
    b = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cur_x, box_y, b_w, box_h)
    b.fill.solid()
    b.fill.fore_color.rgb = RGBColor(0x12, 0x1E, 0x32)
    b.line.color.rgb = clr
    b.line.width = Pt(1)
    
    tf = b.text_frame
    tf.word_wrap = True
    tf.clear()
    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    r1 = p1.add_run()
    r1.text = stitle
    r1.font.name = "Segoe UI"
    r1.font.size = Pt(7.5)
    r1.font.bold = True
    r1.font.color.rgb = clr
    
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(2)
    r2 = p2.add_run()
    r2.text = ssub
    r2.font.name = "Segoe UI"
    r2.font.size = Pt(6.5)
    r2.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

    # Special note for step 2 (4-Model Ensemble): FinBERT auxiliary input
    if i == 2:
        p3 = tf.add_paragraph()
        p3.alignment = PP_ALIGN.CENTER
        p3.space_before = Pt(2)
        r3 = p3.add_run()
        r3.text = "+ FinBERT (Auxiliary NLP)"
        r3.font.name = "Segoe UI"
        r3.font.size = Pt(6.2)
        r3.font.color.rgb = RGBColor(0xFB, 0xBF, 0x24)

    cur_x += b_w
    if i < len(steps) - 1:
        # Arrow
        arr = slide.shapes.add_textbox(cur_x, arrow_y, gap, 250000)
        tf_a = arr.text_frame
        tf_a.clear()
        p_a = tf_a.paragraphs[0]
        p_a.alignment = PP_ALIGN.CENTER
        r_a = p_a.add_run()
        r_a.text = "\u2192"
        r_a.font.name = "Segoe UI"
        r_a.font.size = Pt(12)
        r_a.font.bold = True
        r_a.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)
        cur_x += gap

prs.save(dst)
print("Saved scratch/test_slide10_flow.pptx successfully!")
