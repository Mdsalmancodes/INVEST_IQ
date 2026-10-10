import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml import parse_xml

prs = Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide = prs.slides[13] # Slide 14 is index 13

# Clean up previously added content shapes (keep original shapes 0 to 9)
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
p_sub.text = "Real-data inference verification across the five production benchmark assets"
p_sub.font.name = "Segoe UI"
p_sub.font.size = Pt(11)
p_sub.font.color.rgb = RGBColor.from_string("94A3B8")

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    for child in list(tcPr):
        if child.tag.endswith('solidFill'):
            tcPr.remove(child)
    solidFill = parse_xml(f'<a:solidFill xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:srgbClr val="{fill_hex}"/></a:solidFill>')
    tcPr.append(solidFill)

def set_cell_margins(cell, top=0.06, bottom=0.06, left=0.08, right=0.08):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.set('marT', str(int(top * 914400)))
    tcPr.set('marB', str(int(bottom * 914400)))
    tcPr.set('marL', str(int(left * 914400)))
    tcPr.set('marR', str(int(right * 914400)))

# Coordinates
x_left = 731520
w_left = 6220000

x_right = 7211520
w_right = 4248655

y_top = 1440000

# ============================================================
# LEFT COLUMN - SECTION 1: BENCHMARK INFERENCE TABLE
# ============================================================

# Section header label above table
lbl_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x_left, y_top, w_left, 280000)
lbl_shape.fill.solid()
lbl_shape.fill.fore_color.rgb = RGBColor.from_string("0B1524")
lbl_shape.line.color.rgb = RGBColor.from_string("1E3A5F")
lbl_shape.line.width = Pt(1)

tf_lbl = lbl_shape.text_frame
tf_lbl.vertical_anchor = MSO_ANCHOR.MIDDLE
tf_lbl.margin_left = Inches(0.14)
tf_lbl.margin_right = Inches(0.14)
tf_lbl.margin_top = Inches(0.02)
tf_lbl.margin_bottom = Inches(0.02)
p_lbl = tf_lbl.paragraphs[0]
r1 = p_lbl.add_run()
r1.text = "PRODUCTION BENCHMARK ASSET VERIFICATION  "
r1.font.name = "Segoe UI"
r1.font.size = Pt(9.5)
r1.font.bold = True
r1.font.color.rgb = RGBColor.from_string("00F0FF")

r2 = p_lbl.add_run()
r2.text = "|   REAL NSE MARKET DATA (v1 ARTIFACTS)"
r2.font.name = "Segoe UI"
r2.font.size = Pt(8.5)
r2.font.color.rgb = RGBColor.from_string("94A3B8")

# Table
table_top = y_top + 320000
table_h = 1880000
cols = 5
rows = 6

tbl_shape = slide.shapes.add_table(rows, cols, x_left, table_top, w_left, table_h)
tbl = tbl_shape.table

# Column widths
col_widths = [1400000, 1200000, 1320000, 1050000, 1250000]
for idx, w in enumerate(col_widths):
    tbl.columns[idx].width = w

headers = ["Asset", "Production Verdict", "Consensus Probability", "Delta", "Confidence"]

for c_idx, h_text in enumerate(headers):
    cell = tbl.cell(0, c_idx)
    set_cell_background(cell, "0E1E34")
    set_cell_margins(cell, top=0.06, bottom=0.06, left=0.06, right=0.06)
    tf = cell.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.text = h_text
    p.font.name = "Segoe UI"
    p.font.size = Pt(9)
    p.font.bold = True
    p.font.color.rgb = RGBColor.from_string("00F0FF")
    p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER

table_data = [
    ("RELIANCE.NS", "HOLD", "0.4674", "-0.0326", "0.0647"),
    ("TCS.NS", "HOLD", "0.4467", "-0.0533", "0.1032"),
    ("INFY.NS", "HOLD", "0.4560", "-0.0440", "0.0860"),
    ("HDFCBANK.NS", "HOLD", "0.4204", "-0.0796", "0.1539"),
    ("ICICIBANK.NS", "HOLD", "0.4364", "-0.0636", "0.1201"),
]

for r_idx, row_values in enumerate(table_data):
    row_bg = "0B1320" if r_idx % 2 == 0 else "070E18"
    for c_idx, val in enumerate(row_values):
        cell = tbl.cell(r_idx + 1, c_idx)
        set_cell_background(cell, row_bg)
        set_cell_margins(cell, top=0.06, bottom=0.06, left=0.08, right=0.08)
        tf = cell.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.text = val
        p.font.name = "Segoe UI"
        
        if c_idx == 0:
            # Asset
            p.font.size = Pt(10)
            p.font.bold = True
            p.font.color.rgb = RGBColor.from_string("FFFFFF")
            p.alignment = PP_ALIGN.LEFT
        elif c_idx == 1:
            # Verdict
            p.font.size = Pt(9.5)
            p.font.bold = True
            p.font.color.rgb = RGBColor.from_string("FBBF24") # Amber/Gold
            p.alignment = PP_ALIGN.CENTER
        elif c_idx == 2:
            # Consensus Probability
            p.font.size = Pt(9.5)
            p.font.bold = True
            p.font.color.rgb = RGBColor.from_string("38BDF8") # Cyan
            p.alignment = PP_ALIGN.CENTER
        elif c_idx == 3:
            # Delta
            p.font.size = Pt(9.5)
            p.font.color.rgb = RGBColor.from_string("CBD5E1") # Silver
            p.alignment = PP_ALIGN.CENTER
        else:
            # Confidence
            p.font.size = Pt(9.5)
            p.font.bold = True
            p.font.color.rgb = RGBColor.from_string("34D399") # Emerald
            p.alignment = PP_ALIGN.CENTER


# ============================================================
# LEFT COLUMN - SECTION 2: VALIDATION SUMMARY BOX
# ============================================================
summary_top = table_top + table_h + 100000
summary_h = 6120000 - summary_top

box_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x_left, summary_top, w_left, summary_h)
box_shape.fill.solid()
box_shape.fill.fore_color.rgb = RGBColor.from_string("08101C")
box_shape.line.color.rgb = RGBColor.from_string("1E3A5F")
box_shape.line.width = Pt(1)

tf_box = box_shape.text_frame
tf_box.vertical_anchor = MSO_ANCHOR.TOP
tf_box.margin_left = Inches(0.18)
tf_box.margin_right = Inches(0.18)
tf_box.margin_top = Inches(0.12)
tf_box.margin_bottom = Inches(0.10)
tf_box.word_wrap = True

# Title paragraph
p_btitle = tf_box.paragraphs[0]
p_btitle.space_after = Pt(4)
r_tag = p_btitle.add_run()
r_tag.text = "REAL-DATA END-TO-END VERIFICATION  "
r_tag.font.name = "Segoe UI"
r_tag.font.size = Pt(11)
r_tag.font.bold = True
r_tag.font.color.rgb = RGBColor.from_string("00FFC2")

r_subtag = p_btitle.add_run()
r_subtag.text = "(Deterministic Production Inference)"
r_subtag.font.name = "Segoe UI"
r_subtag.font.size = Pt(9)
r_subtag.font.color.rgb = RGBColor.from_string("94A3B8")

bullets = [
    "5 production benchmark NSE assets tested",
    "Real historical OHLCV data used",
    "Active production model artifacts loaded",
    "Deterministic inference verified",
    "Consensus probabilities mathematically recomputed and matched exactly",
    "All five benchmark assets returned HOLD under the current production decision band"
]

for b_text in bullets:
    p_b = tf_box.add_paragraph()
    p_b.space_after = Pt(2.5)
    r_bullet = p_b.add_run()
    r_bullet.text = "• "
    r_bullet.font.name = "Segoe UI"
    r_bullet.font.size = Pt(9.5)
    r_bullet.font.bold = True
    r_bullet.font.color.rgb = RGBColor.from_string("00F0FF")
    
    r_content = p_b.add_run()
    r_content.text = b_text
    r_content.font.name = "Segoe UI"
    r_content.font.size = Pt(9.5)
    r_content.font.color.rgb = RGBColor.from_string("E2E8F0")

# Mathematical formula note paragraph
p_formula = tf_box.add_paragraph()
p_formula.space_before = Pt(4)
r_f1 = p_formula.add_run()
r_f1.text = "Consensus Formula: "
r_f1.font.name = "Segoe UI"
r_f1.font.size = Pt(8.5)
r_f1.font.bold = True
r_f1.font.color.rgb = RGBColor.from_string("38BDF8")

r_f2 = p_formula.add_run()
r_f2.text = "P_consensus = 0.50 + (Δ / 2)   |   Decision Band: [0.40, 0.60] → Neutral / HOLD"
r_f2.font.name = "Segoe UI"
r_f2.font.size = Pt(8.5)
r_f2.font.color.rgb = RGBColor.from_string("94A3B8")


# ============================================================
# RIGHT COLUMN: FINAL PRODUCTION MODEL ROLES
# ============================================================
right_top = y_top
right_h = 6120000 - right_top

container_right = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x_right, right_top, w_right, right_h)
container_right.fill.solid()
container_right.fill.fore_color.rgb = RGBColor.from_string("08101C")
container_right.line.color.rgb = RGBColor.from_string("1E3A5F")
container_right.line.width = Pt(1)

# Header textbox inside right container
hdr_tb = slide.shapes.add_textbox(x_right + 180000, right_top + 140000, w_right - 360000, 520000)
tf_hdr = hdr_tb.text_frame
tf_hdr.word_wrap = True
tf_hdr.margin_left = tf_hdr.margin_right = tf_hdr.margin_top = tf_hdr.margin_bottom = 0

p_h1 = tf_hdr.paragraphs[0]
r_h1 = p_h1.add_run()
r_h1.text = "FINAL PRODUCTION MODEL ROLES"
r_h1.font.name = "Segoe UI"
r_h1.font.size = Pt(12)
r_h1.font.bold = True
r_h1.font.color.rgb = RGBColor.from_string("FFFFFF")

p_h2 = tf_hdr.add_paragraph()
r_h2 = p_h2.add_run()
r_h2.text = "Verified model responsibilities in production architecture v1"
r_h2.font.name = "Segoe UI"
r_h2.font.size = Pt(8.5)
r_h2.font.color.rgb = RGBColor.from_string("94A3B8")

# 5 Model Roles cards
model_roles = [
    {
        "name": "Random Forest + XGBoost",
        "arrow": "→ Directional classification signals",
        "detail": "Supervised tree ensembles generating binary directional probabilities",
        "color": "00F0FF"
    },
    {
        "name": "LSTM + ARIMA",
        "arrow": "→ Continuous return forecasts",
        "detail": "Deep sequential temporal modeling + statistical linear baseline",
        "color": "00FFC2"
    },
    {
        "name": "Decision Engine",
        "arrow": "→ Weighted multi-model consensus and BUY / HOLD / SELL decision",
        "detail": "Deterministic weighted voting aggregation with neutral-band policy",
        "color": "38BDF8"
    },
    {
        "name": "SHAP",
        "arrow": "→ Tree-model feature explainability",
        "detail": "TreeExplainer computing local attributions and global feature importances",
        "color": "FBBF24"
    },
    {
        "name": "FinBERT",
        "arrow": "→ Auxiliary financial sentiment analysis",
        "detail": "Financial domain NLP contextual scoring (non-blocking auxiliary input)",
        "color": "2DD4BF"
    }
]

cards_start_y = right_top + 680000
card_h = 700000
card_gap = 60000
card_w = w_right - 320000
card_x = x_right + 160000

for idx, role in enumerate(model_roles):
    cy = cards_start_y + idx * (card_h + card_gap)
    c_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, card_x, cy, card_w, card_h)
    c_shape.fill.solid()
    c_shape.fill.fore_color.rgb = RGBColor.from_string("0B1524")
    c_shape.line.color.rgb = RGBColor.from_string("1E2E44")
    c_shape.line.width = Pt(1)
    
    tf_c = c_shape.text_frame
    tf_c.word_wrap = True
    tf_c.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_c.margin_left = Inches(0.18)
    tf_c.margin_right = Inches(0.18)
    tf_c.margin_top = Inches(0.04)
    tf_c.margin_bottom = Inches(0.04)
    
    # Title paragraph - LEFT ALIGNED
    p1 = tf_c.paragraphs[0]
    p1.alignment = PP_ALIGN.LEFT
    p1.space_after = Pt(1)
    r_name = p1.add_run()
    r_name.text = role["name"]
    r_name.font.name = "Segoe UI"
    r_name.font.size = Pt(10.5)
    r_name.font.bold = True
    r_name.font.color.rgb = RGBColor.from_string(role["color"])
    
    # Arrow text - LEFT ALIGNED
    p2 = tf_c.add_paragraph()
    p2.alignment = PP_ALIGN.LEFT
    p2.space_after = Pt(1)
    r_arr = p2.add_run()
    r_arr.text = role["arrow"]
    r_arr.font.name = "Segoe UI"
    r_arr.font.size = Pt(9)
    r_arr.font.bold = True
    r_arr.font.color.rgb = RGBColor.from_string("FFFFFF")
    
    # Detail text - LEFT ALIGNED
    p3 = tf_c.add_paragraph()
    p3.alignment = PP_ALIGN.LEFT
    r_det = p3.add_run()
    r_det.text = role["detail"]
    r_det.font.name = "Segoe UI"
    r_det.font.size = Pt(8)
    r_det.font.color.rgb = RGBColor.from_string("94A3B8")

prs.save("INVEST_IQ_Internal_1_Presentation.pptx")
print("Slide 14 successfully updated and saved to INVEST_IQ_Internal_1_Presentation.pptx!")
