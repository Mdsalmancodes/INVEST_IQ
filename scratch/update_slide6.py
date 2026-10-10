import os
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# Theme Colors
BG_OBSIDIAN = RGBColor(2, 7, 13)
BG_CARD = RGBColor(11, 19, 32)
BG_CARD_LIGHT = RGBColor(18, 30, 50)
BG_CARD_ALT = RGBColor(8, 14, 24)
BORDER_SLATE = RGBColor(28, 44, 70)
BORDER_CYAN = RGBColor(0, 240, 255)

ACCENT_CYAN = RGBColor(0, 240, 255)
ACCENT_TEAL = RGBColor(0, 255, 194)
ACCENT_PURPLE = RGBColor(129, 140, 248)
TEXT_WHITE = RGBColor(248, 250, 252)
TEXT_PRIMARY = RGBColor(226, 232, 240)
TEXT_MUTED = RGBColor(148, 163, 184)
LIMIT_ROSE = RGBColor(252, 165, 165)

FONT_MAIN = "Segoe UI"

def update_slide6(input_path, output_path):
    prs = pptx.Presentation(input_path)
    
    # Slide 6 is index 5
    slide = prs.slides[5]
    print(f"Loaded {input_path}, modifying ONLY Slide 6 (index 5)...")
    
    sub_tb = None
    old_table_shape = None
    
    for s in slide.shapes:
        if s.name == "TextBox 5":
            sub_tb = s
        elif s.has_table:
            old_table_shape = s
            
    # 1. Update Subtitle
    if sub_tb and sub_tb.has_text_frame:
        tf = sub_tb.text_frame
        p = tf.paragraphs[0]
        p.text = "Comparative analysis of foundational research supporting the INVEST IQ multi-model architecture"
        p.font.name = FONT_MAIN
        p.font.size = Pt(11)
        p.font.color.rgb = TEXT_MUTED
        print("Updated Subtitle.")

    # 2. Table Data (6 Rows + 1 Header)
    headers = ["Author & Paper", "Methodology / Technique", "Key Contribution", "Identified Limitation"]
    
    papers = [
        ("Nelson et al. (2017)", "Expert Systems with Applications",
         "LSTM for stock-price prediction",
         "Demonstrated LSTM capability for modelling temporal dependencies in financial data.",
         "Performance depends strongly on data quality and changing market regimes."),
         
        ("Ariyo et al. (2014)", "IEEE Int. Conf. on Electronics",
         "ARIMA time-series forecasting",
         "Established ARIMA as a statistical approach for financial time-series prediction.",
         "Assumes linear and relatively stationary patterns and may struggle with nonlinear market behaviour."),
         
        ("Breiman (2001)", "Machine Learning",
         "Random Forest",
         "Introduced an ensemble of decision trees capable of robust nonlinear classification and feature-based prediction.",
         "Large ensembles can increase computational complexity and require appropriate feature selection."),
         
        ("Chen & Guestrin (2016)", "KDD",
         "XGBoost",
         "Introduced an efficient gradient-boosting framework with strong predictive performance on structured data.",
         "Sensitive to hyperparameter selection and may overfit noisy data without appropriate regularization."),
         
        ("Araci (2019)", "FinBERT: Financial Sentiment Analysis",
         "Transformer-based financial sentiment analysis",
         "Demonstrated contextual sentiment analysis specifically adapted to financial text.",
         "Primarily analyses textual information and does not directly model numerical market-price behaviour."),
         
        ("Lundberg & Lee (2017)", "NeurIPS",
         "SHAP Explainability",
         "Introduced a unified framework for explaining individual machine-learning predictions through feature contributions.",
         "Explanation quality depends on the underlying model and the quality of the input features.")
    ]
    
    # Coordinates for the table
    # Card is at left=57.6 pt, top=115.2 pt, width=844.8 pt, height=365.8 pt
    t_left = Pt(68.4)
    t_top = Pt(124.0)
    t_width = Pt(823.2)
    t_height = Pt(348.0)
    
    # Remove old table shape
    if old_table_shape is not None:
        elem = old_table_shape._element
        elem.getparent().remove(elem)
        print("Removed old table.")
        
    # Create new table with 7 rows, 4 columns
    new_table_shape = slide.shapes.add_table(7, 4, t_left, t_top, t_width, t_height)
    table = new_table_shape.table
    
    # Column widths (Total = 823.2 pt)
    table.columns[0].width = Pt(155.0)  # Author & Paper
    table.columns[1].width = Pt(185.0)  # Methodology / Technique
    table.columns[2].width = Pt(245.0)  # Key Contribution
    table.columns[3].width = Pt(238.2)  # Identified Limitation
    
    # Header Row (Row 0)
    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = BG_CARD_LIGHT
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.text_frame.margin_left = Pt(8)
        cell.text_frame.margin_right = Pt(8)
        cell.text_frame.margin_top = Pt(4)
        cell.text_frame.margin_bottom = Pt(4)
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.font.name = FONT_MAIN
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = ACCENT_CYAN
        
    # Data Rows (Rows 1 to 6)
    for r_idx, (author, venue, method, contrib, limit) in enumerate(papers, start=1):
        bg_col = BG_CARD if r_idx % 2 == 1 else BG_CARD_ALT
        
        # Cell 0: Author & Paper
        c0 = table.cell(r_idx, 0)
        c0.fill.solid()
        c0.fill.fore_color.rgb = bg_col
        c0.vertical_anchor = MSO_ANCHOR.MIDDLE
        c0.text_frame.margin_left = Pt(8)
        c0.text_frame.margin_right = Pt(6)
        c0.text_frame.margin_top = Pt(3)
        c0.text_frame.margin_bottom = Pt(3)
        tf0 = c0.text_frame
        p0 = tf0.paragraphs[0]
        p0.text = author
        p0.font.name = FONT_MAIN
        p0.font.size = Pt(8.5)
        p0.font.bold = True
        p0.font.color.rgb = TEXT_WHITE
        
        p0_sub = tf0.add_paragraph()
        p0_sub.text = venue
        p0_sub.font.name = FONT_MAIN
        p0_sub.font.size = Pt(7.5)
        p0_sub.font.bold = False
        p0_sub.font.color.rgb = TEXT_MUTED
        p0_sub.space_before = Pt(1.5)
        
        # Cell 1: Methodology / Technique
        c1 = table.cell(r_idx, 1)
        c1.fill.solid()
        c1.fill.fore_color.rgb = bg_col
        c1.vertical_anchor = MSO_ANCHOR.MIDDLE
        c1.text_frame.margin_left = Pt(8)
        c1.text_frame.margin_right = Pt(6)
        c1.text_frame.margin_top = Pt(3)
        c1.text_frame.margin_bottom = Pt(3)
        p1 = c1.text_frame.paragraphs[0]
        p1.text = method
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(8.0)
        p1.font.bold = True
        p1.font.color.rgb = ACCENT_TEAL
        
        # Cell 2: Key Contribution
        c2 = table.cell(r_idx, 2)
        c2.fill.solid()
        c2.fill.fore_color.rgb = bg_col
        c2.vertical_anchor = MSO_ANCHOR.MIDDLE
        c2.text_frame.margin_left = Pt(8)
        c2.text_frame.margin_right = Pt(6)
        c2.text_frame.margin_top = Pt(3)
        c2.text_frame.margin_bottom = Pt(3)
        p2 = c2.text_frame.paragraphs[0]
        p2.text = contrib
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(7.5)
        p2.font.bold = False
        p2.font.color.rgb = TEXT_PRIMARY
        
        # Cell 3: Identified Limitation
        c3 = table.cell(r_idx, 3)
        c3.fill.solid()
        c3.fill.fore_color.rgb = bg_col
        c3.vertical_anchor = MSO_ANCHOR.MIDDLE
        c3.text_frame.margin_left = Pt(8)
        c3.text_frame.margin_right = Pt(6)
        c3.text_frame.margin_top = Pt(3)
        c3.text_frame.margin_bottom = Pt(3)
        p3 = c3.text_frame.paragraphs[0]
        p3.text = limit
        p3.font.name = FONT_MAIN
        p3.font.size = Pt(7.5)
        p3.font.bold = False
        p3.font.color.rgb = LIMIT_ROSE
        
    prs.save(output_path)
    print(f"[SUCCESS] Saved updated presentation to {output_path}")

if __name__ == "__main__":
    src_pptx = "INVEST_IQ_Internal_1_Presentation.pptx"
    out_pptx = "test_updated_slide6.pptx"
    update_slide6(src_pptx, out_pptx)
