import shutil
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

pptx_path = 'INVEST_IQ_Internal_1_Presentation.pptx'
backup_path = 'INVEST_IQ_Internal_1_Presentation.pptx.slide13_backup'

# 1. Create backup
shutil.copyfile(pptx_path, backup_path)
print(f"Created backup at {backup_path}")

prs = Presentation(pptx_path)
assert len(prs.slides) == 17, f"Expected 17 slides, got {len(prs.slides)}"

slide = prs.slides[12] # Slide 13 (0-indexed)

# 2. Update Title (shape index 2 / TextBox 3)
tb3 = slide.shapes[2]
tf3 = tb3.text_frame
tf3.clear()
p3 = tf3.paragraphs[0]
r3 = p3.add_run()
r3.text = "Test Cases & QA Matrix"
r3.font.name = "Segoe UI"
r3.font.size = Pt(22)
r3.font.bold = True
r3.font.color.rgb = RGBColor(0xF8, 0xFA, 0xFC)

# 3. Update Subtitle (shape index 4 / TextBox 5)
tb5 = slide.shapes[4]
tf5 = tb5.text_frame
tf5.clear()
p5 = tf5.paragraphs[0]
r5 = p5.add_run()
r5.text = "Verification results covering real market data, model inference, API stability, explainability, and end-to-end platform operation"
r5.font.name = "Segoe UI"
r5.font.size = Pt(9.5)
r5.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)

# 4. Table Rows Data
headers = ["TC-ID", "Test Module / Feature", "Input / Condition", "Expected & Observed Result", "Status"]

rows_data = [
    ("TC-01", "Market Data Ingestion", "Real NSE OHLCV retrieved through yfinance", "Valid chronological OHLCV market data retrieved and validated", "PASS / VERIFIED"),
    ("TC-02", "Feature Engineering", "Real historical price series", "17 technical indicators generated without synthetic data", "PASS / VERIFIED"),
    ("TC-03", "Random Forest Classifier", "Production benchmark assets", "Directional classification probability generated successfully", "PASS / VERIFIED"),
    ("TC-04", "XGBoost Classifier", "Production benchmark assets", "Directional classification probability generated successfully", "PASS / VERIFIED"),
    ("TC-05", "LSTM Return Forecast", "Historical sequential market features", "Continuous return forecast generated successfully", "PASS / VERIFIED"),
    ("TC-06", "ARIMA Time-Series Forecast", "Historical closing-price series", "Continuous time-series forecast generated successfully", "PASS / VERIFIED"),
    ("TC-07", "Decision Engine", "RF + XGB + LSTM + ARIMA outputs", "Deterministic weighted consensus and BUY/HOLD/SELL verdict generated", "PASS / VERIFIED"),
    ("TC-08", "SHAP Explainability", "Tree-model inference", "Feature-level SHAP attribution generated successfully", "PASS / VERIFIED"),
    ("TC-09", "API & Frontend Integration", "End-to-end application flow", "Core API, AI service, database, cache, and web interface operate successfully", "PASS / VERIFIED"),
    ("TC-10", "Full Regression Suite", "Complete INVEST IQ repository", "1,143 automated tests passed with 0 failures", "PASS / VERIFIED"),
]

# Find and remove old table shape
old_table_shape = None
for s in slide.shapes:
    if s.has_table:
        old_table_shape = s
        break

if old_table_shape is not None:
    sp = old_table_shape._element
    sp.getparent().remove(sp)

# Table coordinates
t_left = 868680
t_top = 1520000
t_width = 10454335
t_height = 3450000 # 11 rows

new_tbl_shape = slide.shapes.add_table(11, 5, t_left, t_top, t_width, t_height)
tbl = new_tbl_shape.table

# Set Column Widths (total = 10454335)
col_widths = [822960, 2400000, 2750000, 3181375, 1300000]
for idx, w in enumerate(col_widths):
    tbl.columns[idx].width = w

# Row Heights
tbl.rows[0].height = 330000
for r_i in range(1, 11):
    tbl.rows[r_i].height = 312000

# Theme Colors
BG_HEADER = RGBColor(0x12, 0x1E, 0x32)
BG_ROW_ODD = RGBColor(0x0B, 0x13, 0x20)
BG_ROW_EVEN = RGBColor(0x07, 0x0D, 0x16)

CLR_CYAN = RGBColor(0x00, 0xF0, 0xFF)
CLR_WHITE = RGBColor(0xF8, 0xFA, 0xFC)
CLR_SLATE_LIGHT = RGBColor(0xE2, 0xE8, 0xF0)
CLR_SLATE_MUTED = RGBColor(0x94, 0xA3, 0xB8)
CLR_GREEN = RGBColor(0x34, 0xD3, 0x99)

# Format Header Row
for c_idx, h_text in enumerate(headers):
    cell = tbl.cell(0, c_idx)
    cell.fill.solid()
    cell.fill.fore_color.rgb = BG_HEADER
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.text_frame.margin_left = 60000
    cell.text_frame.margin_right = 60000
    cell.text_frame.margin_top = 20000
    cell.text_frame.margin_bottom = 20000
    
    tf = cell.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    if c_idx in [0, 4]:
        p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = h_text
    r.font.name = "Segoe UI"
    r.font.size = Pt(8.5)
    r.font.bold = True
    r.font.color.rgb = CLR_CYAN

# Format Data Rows
for r_idx, row in enumerate(rows_data, start=1):
    bg_clr = BG_ROW_ODD if r_idx % 2 == 1 else BG_ROW_EVEN
    
    for c_idx, val in enumerate(row):
        cell = tbl.cell(r_idx, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg_clr
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.text_frame.margin_left = 60000
        cell.text_frame.margin_right = 60000
        cell.text_frame.margin_top = 20000
        cell.text_frame.margin_bottom = 20000
        
        tf = cell.text_frame
        tf.clear()
        p = tf.paragraphs[0]
        
        if c_idx == 0: # TC-ID
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = "Segoe UI"
            r.font.size = Pt(8)
            r.font.bold = True
            r.font.color.rgb = CLR_CYAN
        elif c_idx == 1: # Test Module / Feature
            r = p.add_run()
            r.text = val
            r.font.name = "Segoe UI"
            r.font.size = Pt(8)
            r.font.bold = True
            r.font.color.rgb = CLR_WHITE
        elif c_idx == 2: # Input / Condition
            r = p.add_run()
            r.text = val
            r.font.name = "Segoe UI"
            r.font.size = Pt(7.5)
            r.font.color.rgb = CLR_SLATE_MUTED
        elif c_idx == 3: # Expected & Observed Result
            r = p.add_run()
            r.text = val
            r.font.name = "Segoe UI"
            r.font.size = Pt(7.5)
            r.font.color.rgb = CLR_SLATE_LIGHT
        elif c_idx == 4: # Status
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.name = "Segoe UI"
            r.font.size = Pt(7.8)
            r.font.bold = True
            r.font.color.rgb = CLR_GREEN

# 5. Verification Note Below Table
note_top = 5050000
note_h = 960000
box_w = 5120000
gap_x = 214335

# Box A: Test Suite Verification Metrics (Left)
box_a = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, t_left, note_top, box_w, note_h)
box_a.fill.solid()
box_a.fill.fore_color.rgb = RGBColor(0x0B, 0x13, 0x20)
box_a.line.color.rgb = RGBColor(0x1C, 0x2C, 0x46)
box_a.line.width = Pt(1)

tf_a = box_a.text_frame
tf_a.vertical_anchor = MSO_ANCHOR.MIDDLE
tf_a.margin_left = 120000
tf_a.margin_right = 120000
tf_a.margin_top = 40000
tf_a.margin_bottom = 40000
tf_a.clear()

p_a1 = tf_a.paragraphs[0]
r_a1 = p_a1.add_run()
r_a1.text = "TEST SUITE VERIFICATION BREAKDOWN (100% PASS RATE)"
r_a1.font.name = "Segoe UI"
r_a1.font.size = Pt(7.5)
r_a1.font.bold = True
r_a1.font.color.rgb = RGBColor(0x00, 0xFF, 0xC2)

p_a2 = tf_a.add_paragraph()
p_a2.space_before = Pt(3)
r_a2_1 = p_a2.add_run()
r_a2_1.text = "AI Service: "
r_a2_1.font.name = "Segoe UI"
r_a2_1.font.size = Pt(7.5)
r_a2_1.font.color.rgb = CLR_SLATE_MUTED

r_a2_2 = p_a2.add_run()
r_a2_2.text = "377 passed / 0 failed   \u2022   "
r_a2_2.font.name = "Segoe UI"
r_a2_2.font.size = Pt(7.5)
r_a2_2.font.color.rgb = CLR_SLATE_LIGHT

r_a2_3 = p_a2.add_run()
r_a2_3.text = "Core API: "
r_a2_3.font.name = "Segoe UI"
r_a2_3.font.size = Pt(7.5)
r_a2_3.font.color.rgb = CLR_SLATE_MUTED

r_a2_4 = p_a2.add_run()
r_a2_4.text = "584 passed / 0 failed"
r_a2_4.font.name = "Segoe UI"
r_a2_4.font.size = Pt(7.5)
r_a2_4.font.color.rgb = CLR_SLATE_LIGHT

p_a3 = tf_a.add_paragraph()
p_a3.space_before = Pt(2)
r_a3_1 = p_a3.add_run()
r_a3_1.text = "Web Frontend: "
r_a3_1.font.name = "Segoe UI"
r_a3_1.font.size = Pt(7.5)
r_a3_1.font.color.rgb = CLR_SLATE_MUTED

r_a3_2 = p_a3.add_run()
r_a3_2.text = "182 passed / 0 failed   \u2022   "
r_a3_2.font.name = "Segoe UI"
r_a3_2.font.size = Pt(7.5)
r_a3_2.font.color.rgb = CLR_SLATE_LIGHT

r_a3_3 = p_a3.add_run()
r_a3_3.text = "Total Suite: "
r_a3_3.font.name = "Segoe UI"
r_a3_3.font.size = Pt(7.5)
r_a3_3.font.bold = True
r_a3_3.font.color.rgb = CLR_CYAN

r_a3_4 = p_a3.add_run()
r_a3_4.text = "1,143 passed / 0 failed"
r_a3_4.font.name = "Segoe UI"
r_a3_4.font.size = Pt(7.5)
r_a3_4.font.bold = True
r_a3_4.font.color.rgb = CLR_GREEN

# Box B: Real-Data Benchmark Assets (Right)
box_b_left = t_left + box_w + gap_x
box_b = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, box_b_left, note_top, box_w, note_h)
box_b.fill.solid()
box_b.fill.fore_color.rgb = RGBColor(0x0B, 0x13, 0x20)
box_b.line.color.rgb = RGBColor(0x1C, 0x2C, 0x46)
box_b.line.width = Pt(1)

tf_b = box_b.text_frame
tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
tf_b.margin_left = 120000
tf_b.margin_right = 120000
tf_b.margin_top = 40000
tf_b.margin_bottom = 40000
tf_b.clear()

p_b1 = tf_b.paragraphs[0]
r_b1 = p_b1.add_run()
r_b1.text = "REAL-DATA BENCHMARK ASSETS (NSE LIVE DATA)"
r_b1.font.name = "Segoe UI"
r_b1.font.size = Pt(7.5)
r_b1.font.bold = True
r_b1.font.color.rgb = RGBColor(0x00, 0xF0, 0xFF)

p_b2 = tf_b.add_paragraph()
p_b2.space_before = Pt(3)
r_b2 = p_b2.add_run()
r_b2.text = "RELIANCE.NS   \u00b7   TCS.NS   \u00b7   INFY.NS   \u00b7   HDFCBANK.NS   \u00b7   ICICIBANK.NS"
r_b2.font.name = "Segoe UI"
r_b2.font.size = Pt(8)
r_b2.font.bold = True
r_b2.font.color.rgb = CLR_WHITE

p_b3 = tf_b.add_paragraph()
p_b3.space_before = Pt(2)
r_b3 = p_b3.add_run()
r_b3.text = "Empirical verification conducted on live NSE market feeds ingested via yfinance connector"
r_b3.font.name = "Segoe UI"
r_b3.font.size = Pt(7)
r_b3.font.color.rgb = CLR_SLATE_MUTED

prs.save(pptx_path)
print(f"Successfully updated Slide 13 in {pptx_path}!")
