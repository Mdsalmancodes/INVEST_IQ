import shutil
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls

# Load presentation
src = 'INVEST_IQ_Internal_1_Presentation.pptx'
dst = 'scratch/test_slide10_tall.pptx'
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

# ----------------- TIER 1 -----------------
# Pill Badge: Rounded Rectangle 12 (shape 11)
s12 = slide.shapes[11]
tf12 = s12.text_frame
tf12.clear()
p12 = tf12.paragraphs[0]
p12.alignment = PP_ALIGN.CENTER
r12 = p12.add_run()
r12.text = "TIER 1: CLIENT & PRESENTATION"
r12.font.name = "Segoe UI"
r12.font.size = Pt(8)
r12.font.bold = True
r12.font.color.rgb = RGBColor(0x00, 0xF0, 0xFF)

# Main Heading: TextBox 13 (shape 12)
s13 = slide.shapes[12]
tf13 = s13.text_frame
tf13.clear()
p13 = tf13.paragraphs[0]
p13.alignment = PP_ALIGN.CENTER
r13 = p13.add_run()
r13.text = "NEXT.JS 15 FRONTEND"
r13.font.name = "Segoe UI"
r13.font.size = Pt(11)
r13.font.bold = True
r13.font.color.rgb = RGBColor(0xF8, 0xFA, 0xFC)

# Description: TextBox 14 (shape 13)
s14 = slide.shapes[13]
tf14 = s14.text_frame
tf14.clear()
p14 = tf14.paragraphs[0]
r14 = p14.add_run()
r14.text = "Interactive web interface for market discovery, AI insights, portfolio management, watchlists, alerts, and financial analysis."
r14.font.name = "Segoe UI"
r14.font.size = Pt(8.5)
r14.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

# Bullets: TextBox 15 (shape 14)
s15 = slide.shapes[14]
tf15 = s15.text_frame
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
    p.space_before = Pt(6)
    r = p.add_run()
    r.text = f"\u2022  {b}"
    r.font.name = "Segoe UI"
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

# Status line for Tier 1
p_stat1 = tf15.add_paragraph()
p_stat1.space_before = Pt(12)
r_dot1 = p_stat1.add_run()
r_dot1.text = "\u2022  Status: "
r_dot1.font.name = "Segoe UI"
r_dot1.font.size = Pt(8.5)
r_dot1.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
r_val1 = p_stat1.add_run()
r_val1.text = "VERIFIED"
r_val1.font.name = "Segoe UI"
r_val1.font.size = Pt(8.5)
r_val1.font.bold = True
r_val1.font.color.rgb = RGBColor(0x00, 0xFF, 0xC2)


# ----------------- TIER 2 -----------------
# Pill Badge: Rounded Rectangle 17 (shape 16)
s17 = slide.shapes[16]
tf17 = s17.text_frame
tf17.clear()
p17 = tf17.paragraphs[0]
p17.alignment = PP_ALIGN.CENTER
r17 = p17.add_run()
r17.text = "TIER 2: CORE APPLICATION & DATA"
r17.font.name = "Segoe UI"
r17.font.size = Pt(8)
r17.font.bold = True
r17.font.color.rgb = RGBColor(0x00, 0xFF, 0xC2)

# Main Heading: TextBox 18 (shape 17)
s18 = slide.shapes[17]
tf18 = s18.text_frame
tf18.clear()
p18 = tf18.paragraphs[0]
p18.alignment = PP_ALIGN.CENTER
r18 = p18.add_run()
r18.text = "FASTAPI + POSTGRESQL / REDIS"
r18.font.name = "Segoe UI"
r18.font.size = Pt(11)
r18.font.bold = True
r18.font.color.rgb = RGBColor(0xF8, 0xFA, 0xFC)

# Description: TextBox 19 (shape 18)
s19 = slide.shapes[18]
tf19 = s19.text_frame
tf19.clear()
p19 = tf19.paragraphs[0]
r19 = p19.add_run()
r19.text = "Core business services manage authentication, market data, portfolios, transactions, alerts, caching, and persistent application state."
r19.font.name = "Segoe UI"
r19.font.size = Pt(8.5)
r19.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

# Bullets: TextBox 20 (shape 19)
s20 = slide.shapes[19]
tf20 = s20.text_frame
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
    p.space_before = Pt(6)
    r = p.add_run()
    r.text = f"\u2022  {b}"
    r.font.name = "Segoe UI"
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

# Status line for Tier 2
p_stat2 = tf20.add_paragraph()
p_stat2.space_before = Pt(12)
r_dot2 = p_stat2.add_run()
r_dot2.text = "\u2022  Status: "
r_dot2.font.name = "Segoe UI"
r_dot2.font.size = Pt(8.5)
r_dot2.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
r_val2 = p_stat2.add_run()
r_val2.text = "VERIFIED"
r_val2.font.name = "Segoe UI"
r_val2.font.size = Pt(8.5)
r_val2.font.bold = True
r_val2.font.color.rgb = RGBColor(0x00, 0xFF, 0xC2)


# ----------------- TIER 3 -----------------
# Pill Badge: Rounded Rectangle 22 (shape 21)
s22 = slide.shapes[21]
tf22 = s22.text_frame
tf22.clear()
p22 = tf22.paragraphs[0]
p22.alignment = PP_ALIGN.CENTER
r22 = p22.add_run()
r22.text = "TIER 3: AI INFERENCE & DECISION"
r22.font.name = "Segoe UI"
r22.font.size = Pt(8)
r22.font.bold = True
r22.font.color.rgb = RGBColor(0x81, 0x8C, 0xF8)

# Main Heading: TextBox 23 (shape 22)
s23 = slide.shapes[22]
tf23 = s23.text_frame
tf23.clear()
p23 = tf23.paragraphs[0]
p23.alignment = PP_ALIGN.CENTER
r23 = p23.add_run()
r23.text = "HYBRID ML + DECISION ENGINE + SHAP"
r23.font.name = "Segoe UI"
r23.font.size = Pt(10.5)
r23.font.bold = True
r23.font.color.rgb = RGBColor(0xF8, 0xFA, 0xFC)

# Description: TextBox 24 (shape 23)
s24 = slide.shapes[23]
tf24 = s24.text_frame
tf24.clear()
p24 = tf24.paragraphs[0]
r24 = p24.add_run()
r24.text = "Production AI inference combines complementary time-series and machine-learning models with weighted decision logic and explainability."
r24.font.name = "Segoe UI"
r24.font.size = Pt(8.5)
r24.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

# Bullets: TextBox 25 (shape 24)
s25 = slide.shapes[24]
tf25 = s25.text_frame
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
    p.space_before = Pt(4.5)
    r = p.add_run()
    r.text = f"\u2022  {b}"
    r.font.name = "Segoe UI"
    r.font.size = Pt(8.2)
    r.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

# Status line for Tier 3
p_stat3 = tf25.add_paragraph()
p_stat3.space_before = Pt(8)
r_dot3 = p_stat3.add_run()
r_dot3.text = "\u2022  Status: "
r_dot3.font.name = "Segoe UI"
r_dot3.font.size = Pt(8.5)
r_dot3.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
r_val3 = p_stat3.add_run()
r_val3.text = "VERIFIED"
r_val3.font.name = "Segoe UI"
r_val3.font.size = Pt(8.5)
r_val3.font.bold = True
r_val3.font.color.rgb = RGBColor(0x00, 0xFF, 0xC2)

prs.save(dst)
print("Saved scratch/test_slide10_tall.pptx successfully!")
