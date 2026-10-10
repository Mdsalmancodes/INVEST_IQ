import os
import pptx
from pptx.util import Pt
from pptx.dml.color import RGBColor

FONT_MAIN = "Segoe UI"

# Colors
COLOR_TEXT_WHITE   = RGBColor(248, 250, 252) # #F8FAFC
COLOR_TEXT_PRIMARY = RGBColor(226, 232, 240) # #E2E8F0
COLOR_TEXT_MUTED   = RGBColor(148, 163, 184) # #94A3B8

COLOR_LIMIT_RED    = RGBColor(239, 68, 68)   # #EF4444
COLOR_LIMIT_AMBER  = RGBColor(245, 158, 11)  # #F59E0B

COLOR_BADGE_FILL   = RGBColor(6, 78, 59)     # #064E3B
COLOR_BADGE_TEXT   = RGBColor(52, 211, 153)  # #34D399

def update_slide7(slide):
    print("Updating Slide 7 (Existing System & Limitations)...")
    
    # 1. Update Subtitle (TextBox 5)
    for s in slide.shapes:
        if s.name == "TextBox 5" or "Architectural flow" in getattr(s, "text", ""):
            tf = s.text_frame
            p = tf.paragraphs[0]
            p.text = "Architectural limitations of conventional stock-prediction and trading systems"
            p.font.name = FONT_MAIN
            p.font.size = Pt(11)
            p.font.color.rgb = COLOR_TEXT_MUTED
            print("  Updated Slide 7 subtitle.")
            break

    # 2. Update Conventional Pipeline Visual (TextBox 14, 17, 20, 23, 26)
    # Box 1: Historical Market Data
    tb14 = slide.shapes[13]
    if tb14.has_text_frame:
        p0 = tb14.text_frame.paragraphs[0]
        p0.text = "Historical Market Data"
        p0.font.name = FONT_MAIN
        p0.font.size = Pt(9.5)
        p0.font.bold = True
        p0.font.color.rgb = COLOR_TEXT_WHITE
        p1 = tb14.text_frame.paragraphs[1]
        p1.text = "Static CSV / Daily Price"
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(8.0)
        p1.font.color.rgb = COLOR_TEXT_MUTED

    # Box 2: Basic Preprocessing
    tb17 = slide.shapes[16]
    if tb17.has_text_frame:
        p0 = tb17.text_frame.paragraphs[0]
        p0.text = "Basic Preprocessing"
        p0.font.name = FONT_MAIN
        p0.font.size = Pt(9.5)
        p0.font.bold = True
        p0.font.color.rgb = COLOR_TEXT_WHITE
        p1 = tb17.text_frame.paragraphs[1]
        p1.text = "Simple Log Returns / MinMax"
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(8.0)
        p1.font.color.rgb = COLOR_TEXT_MUTED

    # Box 3: Single / Isolated Model
    tb20 = slide.shapes[19]
    if tb20.has_text_frame:
        p0 = tb20.text_frame.paragraphs[0]
        p0.text = "Single / Isolated Model"
        p0.font.name = FONT_MAIN
        p0.font.size = Pt(9.5)
        p0.font.bold = True
        p0.font.color.rgb = COLOR_TEXT_WHITE
        p1 = tb20.text_frame.paragraphs[1]
        p1.text = "Single ARIMA or Basic LSTM"
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(8.0)
        p1.font.color.rgb = COLOR_TEXT_MUTED

    # Box 4: Point Estimate Output
    tb23 = slide.shapes[22]
    if tb23.has_text_frame:
        p0 = tb23.text_frame.paragraphs[0]
        p0.text = "Point Estimate Output"
        p0.font.name = FONT_MAIN
        p0.font.size = Pt(9.5)
        p0.font.bold = True
        p0.font.color.rgb = COLOR_TEXT_WHITE
        p1 = tb23.text_frame.paragraphs[1]
        p1.text = "Raw Price Number (No Bounds)"
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(8.0)
        p1.font.color.rgb = COLOR_TEXT_MUTED

    # Box 5: Manual Trade Decision
    tb26 = slide.shapes[25]
    if tb26.has_text_frame:
        p0 = tb26.text_frame.paragraphs[0]
        p0.text = "Manual Trade Decision"
        p0.font.name = FONT_MAIN
        p0.font.size = Pt(9.5)
        p0.font.bold = True
        p0.font.color.rgb = COLOR_TEXT_WHITE
        p1 = tb26.text_frame.paragraphs[1]
        p1.text = "Unassisted / Black-Box"
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(8.0)
        p1.font.color.rgb = COLOR_TEXT_MUTED

    # 3. Update the Four Limitation Boxes (TextBox 28, 30, 32, 34)
    limitations = [
        (slide.shapes[27], "VULNERABILITY TO REGIME SHIFTS",
         "A single model may perform inconsistently when market behaviour, volatility, or relationships between indicators change.",
         COLOR_LIMIT_RED),
        (slide.shapes[29], "LIMITED CONTEXTUAL INFORMATION",
         "Price-only approaches may not incorporate potentially useful information from financial text and market context.",
         COLOR_LIMIT_AMBER),
        (slide.shapes[31], "LACK OF UNCERTAINTY AWARENESS",
         "Point forecasts alone may not clearly communicate confidence or the strength of the underlying signal.",
         COLOR_LIMIT_RED),
        (slide.shapes[33], "OPAQUE DECISION REASONING",
         "Conventional systems may provide predictions without clearly explaining which features or model signals contributed to the decision.",
         COLOR_LIMIT_AMBER)
    ]

    for tb, title, desc, title_color in limitations:
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = title
        p0.font.name = FONT_MAIN
        p0.font.size = Pt(10.5)
        p0.font.bold = True
        p0.font.color.rgb = title_color
        
        if len(tf.paragraphs) > 1:
            p1 = tf.paragraphs[1]
        else:
            p1 = tf.add_paragraph()
            
        p1.text = desc
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(9.0)
        p1.font.bold = False
        p1.font.color.rgb = COLOR_TEXT_PRIMARY
        p1.space_before = Pt(8.0)

    print("  Updated Slide 7 limitation boxes successfully.")

def update_slide8(slide, visual_path):
    print("Updating Slide 8 (Proposed System Architecture)...")
    
    # 1. Update Title & Subtitle
    for s in slide.shapes:
        if s.name == "TextBox 3" or "Proposed System" in getattr(s, "text", ""):
            p = s.text_frame.paragraphs[0]
            p.text = "Proposed System Architecture"
            p.font.name = FONT_MAIN
            p.font.size = Pt(22)
            p.font.bold = True
            p.font.color.rgb = COLOR_TEXT_WHITE
        elif s.name == "TextBox 5" or "End-to-end" in getattr(s, "text", ""):
            p = s.text_frame.paragraphs[0]
            p.text = "End-to-end multi-model investment decision-support architecture using real market data, explainability, and auxiliary sentiment analysis"
            p.font.name = FONT_MAIN
            p.font.size = Pt(11)
            p.font.color.rgb = COLOR_TEXT_MUTED
            print("  Updated Slide 8 title and subtitle.")

    # 2. Update Left 5 Layers
    layers = [
        # Layer 1
        {
            'badge_shape': slide.shapes[11], # Rounded Rectangle 12
            'title_shape': slide.shapes[12], # TextBox 13
            'desc_shape': slide.shapes[13],  # TextBox 14
            'title': "LAYER 1: REAL MARKET DATA INGESTION",
            'desc': "Real historical and market data is retrieved through the Yahoo Finance (yfinance) data pipeline and prepared for analysis."
        },
        # Layer 2
        {
            'badge_shape': slide.shapes[15], # Rounded Rectangle 16
            'title_shape': slide.shapes[16], # TextBox 17
            'desc_shape': slide.shapes[17],  # TextBox 18
            'title': "LAYER 2: FEATURE ENGINEERING",
            'desc': "Historical OHLCV data is transformed into structured technical features including RSI, MACD, Bollinger Bands, ATR, ADX, moving averages, VWAP, OBV, ROC, and rolling statistics."
        },
        # Layer 3
        {
            'badge_shape': slide.shapes[19], # Rounded Rectangle 20
            'title_shape': slide.shapes[20], # TextBox 21
            'desc_shape': slide.shapes[21],  # TextBox 22
            'title': "LAYER 3: HYBRID MODEL INFERENCE",
            'desc': "Four production predictive models operate as complementary components: LSTM and ARIMA provide continuous time-series forecasts, while Random Forest and XGBoost provide directional classification signals."
        },
        # Layer 4
        {
            'badge_shape': slide.shapes[23], # Rounded Rectangle 24
            'title_shape': slide.shapes[24], # TextBox 25
            'desc_shape': slide.shapes[25],  # TextBox 26
            'title': "LAYER 4: AUXILIARY FINANCIAL SENTIMENT",
            'desc': "FinBERT analyses relevant financial text and provides supplementary contextual sentiment information."
        },
        # Layer 5
        {
            'badge_shape': slide.shapes[27], # Rounded Rectangle 28
            'title_shape': slide.shapes[28], # TextBox 29
            'desc_shape': slide.shapes[29],  # TextBox 30
            'title': "LAYER 5: DECISION ENGINE & EXPLAINABILITY",
            'desc': "The Decision Engine aggregates the production model outputs using weighted decision logic to generate the final Buy, Hold, or Sell recommendation. SHAP-based explanations provide feature-level interpretability for tree-model predictions."
        }
    ]

    for layer in layers:
        # Badge
        b = layer['badge_shape']
        b.fill.solid()
        b.fill.fore_color.rgb = COLOR_BADGE_FILL
        b.line.color.rgb = COLOR_BADGE_FILL
        if b.has_text_frame:
            p = b.text_frame.paragraphs[0]
            p.text = "VERIFIED"
            p.font.name = FONT_MAIN
            p.font.size = Pt(7.5)
            p.font.bold = True
            p.font.color.rgb = COLOR_BADGE_TEXT
            
        # Title
        t = layer['title_shape']
        if t.has_text_frame:
            p = t.text_frame.paragraphs[0]
            p.text = layer['title']
            p.font.name = FONT_MAIN
            p.font.size = Pt(9.5)
            p.font.bold = True
            p.font.color.rgb = COLOR_TEXT_WHITE
            
        # Description
        d = layer['desc_shape']
        if d.has_text_frame:
            d.text_frame.word_wrap = True
            p = d.text_frame.paragraphs[0]
            p.text = layer['desc']
            p.font.name = FONT_MAIN
            p.font.size = Pt(8.0)
            p.font.bold = False
            p.font.color.rgb = COLOR_TEXT_MUTED
            
    print("  Updated Slide 8 left 5 layers.")

    # 3. Replace Right-Side Visual
    old_shapes_to_remove = []
    for s in slide.shapes:
        if s.name in ["Picture 32", "TextBox 33"] or "6-MODEL" in getattr(s, "text", ""):
            old_shapes_to_remove.append(s)

    for s in old_shapes_to_remove:
        elem = s._element
        elem.getparent().remove(elem)
        print(f"  Removed obsolete shape from right panel: {s.name}")

    pic_left = Pt(579.6)
    pic_top = Pt(126.0)
    pic_w = Pt(312.0)
    pic_h = Pt(344.2)
    slide.shapes.add_picture(visual_path, pic_left, pic_top, pic_w, pic_h)
    print(f"  Inserted new model architecture visual: ({pic_left.pt}, {pic_top.pt}, {pic_w.pt}, {pic_h.pt})")

def build_test_slides(src_path, dst_path, visual_path):
    prs = pptx.Presentation(src_path)
    update_slide7(prs.slides[6]) # Slide 7 (index 6)
    update_slide8(prs.slides[7], visual_path) # Slide 8 (index 7)
    prs.save(dst_path)
    print(f"Test presentation saved successfully to: {dst_path}")

if __name__ == "__main__":
    src = r"c:\md_salman\INVEST_IQ\INVEST_IQ_Internal_1_Presentation.pptx"
    dst = r"c:\md_salman\INVEST_IQ\scratch\test_slide7_8.pptx"
    vis = r"c:\md_salman\INVEST_IQ\scratch\slide8_arch_visual.png"
    build_test_slides(src, dst, vis)
