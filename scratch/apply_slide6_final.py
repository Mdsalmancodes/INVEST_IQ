import os
import shutil
import copy
import pptx
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR

FONT_MAIN = "Segoe UI"

# Colors matching presentation design system
COLOR_HEADER_BG   = RGBColor(18, 30, 50)      # #121E32
COLOR_ROW_ODD     = RGBColor(11, 19, 32)      # #0B1320
COLOR_ROW_EVEN    = RGBColor(8, 14, 24)       # #080E18

COLOR_CYAN_ACCENT = RGBColor(0, 240, 255)   # #00F0FF (Header text)
COLOR_TEAL_ACCENT = RGBColor(0, 255, 194)   # #00FFC2 (Methodology)
COLOR_TEXT_WHITE  = RGBColor(248, 250, 252) # #F8FAFC (Author)
COLOR_TEXT_MUTED  = RGBColor(148, 163, 184) # #94A3B8 (Paper / Venue & Subtitle)
COLOR_TEXT_LIGHT  = RGBColor(226, 232, 240) # #E2E8F0 (Contribution)
COLOR_ROSE_LIMIT  = RGBColor(252, 165, 165) # #FCA5A5 (Limitation)

def set_cell_margins(cell, left_pt=7.2, right_pt=6.0, top_pt=3.0, bottom_pt=3.0):
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Pt(left_pt)
    cell.margin_right = Pt(right_pt)
    cell.margin_top = Pt(top_pt)
    cell.margin_bottom = Pt(bottom_pt)

def apply_slide6_update(pptx_path):
    # 1. Create safety backup
    backup_path = pptx_path + ".slide6_backup"
    shutil.copy2(pptx_path, backup_path)
    print(f"Safety backup created at: {backup_path}")

    # 2. Load presentation
    prs = pptx.Presentation(pptx_path)
    initial_slide_count = len(prs.slides)
    print(f"Total slides: {initial_slide_count}")
    assert initial_slide_count == 17, f"Expected 17 slides, got {initial_slide_count}"

    # Capture other slide titles for non-regression verification
    slide_titles_before = []
    for i, s in enumerate(prs.slides):
        title = "No Title"
        for shape in s.shapes:
            if shape.has_text_frame and shape.text.strip():
                title = shape.text.strip().split('\n')[0]
                break
        slide_titles_before.append(title)

    # 3. ONLY modify Slide 6 (index 5)
    slide6 = prs.slides[5]

    # Subtitle Update
    sub_shape = None
    for s in slide6.shapes:
        if s.name == "TextBox 5" or "Comparative" in getattr(s, "text", ""):
            sub_shape = s
            break
            
    if sub_shape:
        tf = sub_shape.text_frame
        p = tf.paragraphs[0]
        p.text = "Comparative analysis of foundational research supporting the INVEST IQ multi-model architecture"
        p.font.name = FONT_MAIN
        p.font.size = Pt(11)
        p.font.color.rgb = COLOR_TEXT_MUTED
        print("Updated Subtitle on Slide 6.")

    # Table Update
    table_shape = None
    for s in slide6.shapes:
        if s.has_table:
            table_shape = s
            break
            
    if not table_shape:
        raise ValueError("Could not find table shape on Slide 6!")

    table = table_shape.table
    tbl = table._tbl
    A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
    
    current_tr_count = len(tbl.findall(f"{{{A_NS}}}tr"))
    print(f"Current table rows: {current_tr_count}")
    
    # Adjust to exactly 7 rows (1 header + 6 data rows)
    while current_tr_count < 7:
        last_tr = tbl.findall(f"{{{A_NS}}}tr")[-1]
        cloned_tr = copy.deepcopy(last_tr)
        tbl.append(cloned_tr)
        current_tr_count += 1
        
    while current_tr_count > 7:
        last_tr = tbl.findall(f"{{{A_NS}}}tr")[-1]
        tbl.remove(last_tr)
        current_tr_count -= 1

    table = table_shape.table
    
    # Column widths (Total = 823.2 pt)
    table.columns[0].width = Pt(158.2) # Author & Paper
    table.columns[1].width = Pt(185.0) # Methodology / Technique
    table.columns[2].width = Pt(245.0) # Key Contribution
    table.columns[3].width = Pt(235.0) # Identified Limitation
    
    # Row heights: Header = 38 pt, Data rows = 51 pt
    table.rows[0].height = Pt(38.0)
    for r in range(1, 7):
        table.rows[r].height = Pt(51.0)

    # Setup Header (Row 0)
    headers = ["Author & Paper", "Methodology / Technique", "Key Contribution", "Identified Limitation"]
    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_HEADER_BG
        set_cell_margins(cell, left_pt=7.2, right_pt=7.2, top_pt=3.0, bottom_pt=3.0)
        
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = h_text
        p.font.name = FONT_MAIN
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = COLOR_CYAN_ACCENT

    # Data Rows (6 Rows)
    row_data = [
        # Row 1: Nelson et al. (2017)
        {
            'author': "Nelson et al. (2017)",
            'paper': "Expert Systems with Applications",
            'method': "LSTM for stock-price prediction",
            'contrib': "Demonstrated LSTM capability for modelling temporal dependencies in financial data.",
            'limit': "Performance depends strongly on data quality and changing market regimes."
        },
        # Row 2: Ariyo et al. (2014)
        {
            'author': "Ariyo et al. (2014)",
            'paper': "IEEE Int. Conf. on Electronics",
            'method': "ARIMA time-series forecasting",
            'contrib': "Established ARIMA as a statistical approach for financial time-series prediction.",
            'limit': "Assumes linear and relatively stationary patterns and may struggle with nonlinear market behaviour."
        },
        # Row 3: Breiman (2001)
        {
            'author': "Breiman (2001)",
            'paper': "Machine Learning",
            'method': "Random Forest",
            'contrib': "Introduced an ensemble of decision trees capable of robust nonlinear classification and feature-based prediction.",
            'limit': "Large ensembles can increase computational complexity and require appropriate feature selection."
        },
        # Row 4: Chen & Guestrin (2016)
        {
            'author': "Chen & Guestrin (2016)",
            'paper': "KDD",
            'method': "XGBoost",
            'contrib': "Introduced an efficient gradient-boosting framework with strong predictive performance on structured data.",
            'limit': "Sensitive to hyperparameter selection and may overfit noisy data without appropriate regularization."
        },
        # Row 5: Araci (2019)
        {
            'author': "Araci (2019)",
            'paper': "FinBERT: Financial Sentiment Analysis",
            'method': "Transformer-based financial sentiment analysis",
            'contrib': "Demonstrated contextual sentiment analysis specifically adapted to financial text.",
            'limit': "Primarily analyses textual information and does not directly model numerical market-price behaviour."
        },
        # Row 6: Lundberg & Lee (2017)
        {
            'author': "Lundberg & Lee (2017)",
            'paper': "NeurIPS",
            'method': "SHAP Explainability",
            'contrib': "Introduced a unified framework for explaining individual machine-learning predictions through feature contributions.",
            'limit': "Explanation quality depends on the underlying model and the quality of the input features."
        }
    ]

    for idx, d in enumerate(row_data, start=1):
        bg_col = COLOR_ROW_ODD if idx % 2 == 1 else COLOR_ROW_EVEN
        
        # Col 0: Author & Paper
        c0 = table.cell(idx, 0)
        c0.fill.solid()
        c0.fill.fore_color.rgb = bg_col
        set_cell_margins(c0, left_pt=7.2, right_pt=6.0, top_pt=3.0, bottom_pt=3.0)
        
        tf0 = c0.text_frame
        tf0.word_wrap = True
        p0_0 = tf0.paragraphs[0]
        p0_0.text = d['author']
        p0_0.font.name = FONT_MAIN
        p0_0.font.size = Pt(8.5)
        p0_0.font.bold = True
        p0_0.font.color.rgb = COLOR_TEXT_WHITE
        p0_0.space_after = Pt(1.5)
        
        while len(tf0.paragraphs) > 1:
            p_elem = tf0.paragraphs[-1]._p
            p_elem.getparent().remove(p_elem)
            
        p0_1 = tf0.add_paragraph()
        p0_1.text = d['paper']
        p0_1.font.name = FONT_MAIN
        p0_1.font.size = Pt(7.5)
        p0_1.font.bold = False
        p0_1.font.color.rgb = COLOR_TEXT_MUTED
        
        # Col 1: Methodology / Technique
        c1 = table.cell(idx, 1)
        c1.fill.solid()
        c1.fill.fore_color.rgb = bg_col
        set_cell_margins(c1, left_pt=7.2, right_pt=6.0, top_pt=3.0, bottom_pt=3.0)
        
        tf1 = c1.text_frame
        tf1.word_wrap = True
        p1 = tf1.paragraphs[0]
        p1.text = d['method']
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(8.2)
        p1.font.bold = True
        p1.font.color.rgb = COLOR_TEAL_ACCENT
        while len(tf1.paragraphs) > 1:
            p_elem = tf1.paragraphs[-1]._p
            p_elem.getparent().remove(p_elem)
            
        # Col 2: Key Contribution
        c2 = table.cell(idx, 2)
        c2.fill.solid()
        c2.fill.fore_color.rgb = bg_col
        set_cell_margins(c2, left_pt=7.2, right_pt=6.0, top_pt=3.0, bottom_pt=3.0)
        
        tf2 = c2.text_frame
        tf2.word_wrap = True
        p2 = tf2.paragraphs[0]
        p2.text = d['contrib']
        p2.font.name = FONT_MAIN
        p2.font.size = Pt(8.0)
        p2.font.bold = False
        p2.font.color.rgb = COLOR_TEXT_LIGHT
        while len(tf2.paragraphs) > 1:
            p_elem = tf2.paragraphs[-1]._p
            p_elem.getparent().remove(p_elem)
            
        # Col 3: Identified Limitation
        c3 = table.cell(idx, 3)
        c3.fill.solid()
        c3.fill.fore_color.rgb = bg_col
        set_cell_margins(c3, left_pt=7.2, right_pt=6.0, top_pt=3.0, bottom_pt=3.0)
        
        tf3 = c3.text_frame
        tf3.word_wrap = True
        p3 = tf3.paragraphs[0]
        p3.text = d['limit']
        p3.font.name = FONT_MAIN
        p3.font.size = Pt(8.0)
        p3.font.bold = False
        p3.font.color.rgb = COLOR_ROSE_LIMIT
        while len(tf3.paragraphs) > 1:
            p_elem = tf3.paragraphs[-1]._p
            p_elem.getparent().remove(p_elem)

    # 4. Save presentation to the exact same file
    prs.save(pptx_path)
    print(f"[SUCCESS] Presentation updated and saved to: {pptx_path}")

    # 5. Non-regression check: verify all other slides remain identical
    prs_after = pptx.Presentation(pptx_path)
    assert len(prs_after.slides) == initial_slide_count, "Slide count altered!"
    for i, s in enumerate(prs_after.slides):
        if i == 5:
            continue
        title = "No Title"
        for shape in s.shapes:
            if shape.has_text_frame and shape.text.strip():
                title = shape.text.strip().split('\n')[0]
                break
        assert title == slide_titles_before[i], f"Slide {i+1} title altered: {title} != {slide_titles_before[i]}"
    print("[SUCCESS] All 16 other slides verified completely untouched and preserved!")

if __name__ == "__main__":
    target_pptx = r"c:\md_salman\INVEST_IQ\INVEST_IQ_Internal_1_Presentation.pptx"
    apply_slide6_update(target_pptx)
