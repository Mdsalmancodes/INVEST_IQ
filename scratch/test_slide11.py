import shutil
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

src = 'INVEST_IQ_Internal_1_Presentation.pptx'
dst = 'scratch/test_slide11.pptx'
shutil.copyfile(src, dst)

prs = Presentation(dst)
slide = prs.slides[10] # Slide 11 (0-indexed)

# 1. Update Title (TextBox 3, shape index 2)
tb3 = slide.shapes[2]
tf3 = tb3.text_frame
tf3.clear()
p3 = tf3.paragraphs[0]
r3 = p3.add_run()
r3.text = "Implementation Status"
r3.font.name = "Segoe UI"
r3.font.size = Pt(22)
r3.font.bold = True
r3.font.color.rgb = RGBColor(0xF8, 0xFA, 0xFC)

# 2. Update Subtitle (TextBox 5, shape index 4)
tb5 = slide.shapes[4]
tf5 = tb5.text_frame
tf5.clear()
p5 = tf5.paragraphs[0]
r5 = p5.add_run()
r5.text = "Final verification status of the core engineering components across the INVEST IQ platform"
r5.font.name = "Segoe UI"
r5.font.size = Pt(9.5)
r5.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

# 3. Update Left Column Header (TextBox 12, shape index 11)
tb12 = slide.shapes[11]
tf12 = tb12.text_frame
tf12.clear()
p12 = tf12.paragraphs[0]
r12 = p12.add_run()
r12.text = "CORE PLATFORM & INFRASTRUCTURE MODULES"
r12.font.name = "Segoe UI"
r12.font.size = Pt(11)
r12.font.bold = True
r12.font.color.rgb = RGBColor(0x00, 0xF0, 0xFF)

# 4. Left Column Rows (11 rows)
left_rows = [
    "FastAPI Application Core & Router Scaffolding",
    "Yahoo Finance Live Market Data Connector",
    "PostgreSQL Database Schema & Migration Setup",
    "Redis Caching Layer for Market Data",
    "JWT Authentication & Token Handling Services",
    "Portfolio Holdings & Transaction Management API",
    "Interactive OpenAPI Swagger Documentation",
    "Next.js 15 Web Application Layout & Dark UI",
    "Interactive TradingView-Style Candlestick Chart UI",
    "WebSocket Real-Time Notification Infrastructure",
    "Docker Containerization & Multi-Service Compose"
]

# Shape indices for left rows:
# Row 1: tb=13, pill=14
# Row 2: tb=16, pill=17
# Row 3: tb=19, pill=20
# Row 4: tb=22, pill=23
# Row 5: tb=25, pill=26
# Row 6: tb=28, pill=29
# Row 7: tb=31, pill=32
# Row 8: tb=34, pill=35
# Row 9: tb=37, pill=38
# Row 10: tb=40, pill=41
# Row 11: tb=43, pill=44

def set_row(tb_shape, pill_shape, text):
    # Set text box
    tf = tb_shape.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = text
    r.font.name = "Segoe UI"
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)
    
    # Set pill
    pill_shape.fill.solid()
    pill_shape.fill.fore_color.rgb = RGBColor(0x06, 0x4E, 0x3B)
    pill_shape.line.color.rgb = RGBColor(0x06, 0x4E, 0x3B)
    pill_shape.line.width = Pt(1)
    
    tf_p = pill_shape.text_frame
    tf_p.clear()
    p_p = tf_p.paragraphs[0]
    p_p.alignment = PP_ALIGN.CENTER
    r_p = p_p.add_run()
    r_p.text = "VERIFIED"
    r_p.font.name = "Segoe UI"
    r_p.font.size = Pt(7.5)
    r_p.font.bold = True
    r_p.font.color.rgb = RGBColor(0x34, 0xD3, 0x99)

for i, text in enumerate(left_rows):
    tb_idx = 13 + i * 3
    pill_idx = 14 + i * 3
    set_row(slide.shapes[tb_idx], slide.shapes[pill_idx], text)

# 5. Update Right Column Header (TextBox 47, shape index 46)
tb47 = slide.shapes[46]
tf47 = tb47.text_frame
tf47.clear()
p47 = tf47.paragraphs[0]
r47 = p47.add_run()
r47.text = "AI / ML & DECISION PIPELINE MODULES"
r47.font.name = "Segoe UI"
r47.font.size = Pt(11)
r47.font.bold = True
r47.font.color.rgb = RGBColor(0x00, 0xF0, 0xFF)

# 6. Right Column Rows (11 rows)
right_rows = [
    "OHLCV Data Preprocessing & Alignment Pipeline",
    "17 Technical Indicator Computation Engine",
    "Random Forest Directional Classifier",
    "XGBoost Directional Classifier",
    "ARIMA Time-Series Forecast Model",
    "PyTorch LSTM Deep Recurrent Neural Network",
    "FinBERT Financial Sentiment Integration",
    "Model Freshness & Data-Quality Validation",
    "Weighted Multi-Model Decision Engine",
    "SHAP TreeExplainer Explainability",
    "Continuous Multi-Horizon Forecasting"
]

# Shape indices for right rows (before deleting row 12):
# Row 1: tb=48, pill=49
# Row 2: tb=51, pill=52
# Row 3: tb=54, pill=55
# Row 4: tb=57, pill=58
# Row 5: tb=60, pill=61
# Row 6: tb=63, pill=64
# Row 7: tb=66, pill=67
# Row 8: tb=69, pill=70
# Row 9: tb=72, pill=73
# Row 10: tb=75, pill=76
# Row 11: tb=78, pill=79

for i, text in enumerate(right_rows):
    tb_idx = 48 + i * 3
    pill_idx = 49 + i * 3
    set_row(slide.shapes[tb_idx], slide.shapes[pill_idx], text)

# 7. Delete Row 12 in Right Column:
# Row 12: shape 80 (bg strip), shape 81 (text box), shape 82 (pill)
# Delete in reverse order
for s_idx in [82, 81, 80]:
    s = slide.shapes[s_idx]
    sp = s._element
    sp.getparent().remove(sp)

prs.save(dst)
print("Saved scratch/test_slide11.pptx successfully!")
