import os
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

# Theme Colors
BG_OBSIDIAN = RGBColor(2, 7, 13)
BG_CARD = RGBColor(11, 19, 32)
BORDER_SLATE = RGBColor(28, 44, 70)
BORDER_CYAN = RGBColor(0, 240, 255)

ACCENT_CYAN = RGBColor(0, 240, 255)
ACCENT_TEAL = RGBColor(0, 255, 194)
ACCENT_PURPLE = RGBColor(129, 140, 248)
ACCENT_RED = RGBColor(239, 68, 68)
TEXT_WHITE = RGBColor(248, 250, 252)
TEXT_PRIMARY = RGBColor(226, 232, 240)
TEXT_MUTED = RGBColor(148, 163, 184)

FONT_MAIN = "Segoe UI"

def update_slide5(input_path, output_path, new_visual_path):
    prs = pptx.Presentation(input_path)
    
    # Slide 5 is index 4
    slide = prs.slides[4]
    print(f"Loaded {input_path}, modifying ONLY Slide 5 (index 4)...")
    
    left_tb = None
    right_tb = None
    old_pic = None
    
    for s in slide.shapes:
        if s.name == "TextBox 12":
            left_tb = s
        elif s.name == "TextBox 14":
            right_tb = s
        elif s.name == "Picture 15":
            old_pic = s
            
    # 1. LEFT COLUMN: LIMITATIONS OF CONVENTIONAL SYSTEMS
    if left_tb and left_tb.has_text_frame:
        left_tb.left = Pt(75.6)
        left_tb.top = Pt(138.2)
        left_tb.width = Pt(375.8)
        left_tb.height = Pt(332.0)
        
        tf = left_tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.clear()
        
        p_head = tf.paragraphs[0]
        p_head.text = "LIMITATIONS OF CONVENTIONAL SYSTEMS"
        p_head.font.name = FONT_MAIN
        p_head.font.size = Pt(11)
        p_head.font.bold = True
        p_head.font.color.rgb = ACCENT_RED
        
        left_points = [
            ("1. ISOLATED SINGLE-MODEL APPROACHES",
             "Many existing systems rely on a single prediction technique, which may not capture different temporal and non-linear patterns present in market data."),
            ("2. ABSENCE OF MULTI-SIGNAL ANALYSIS",
             "Price-based analysis alone may overlook complementary information from different modelling approaches and relevant financial text."),
            ("3. LIMITED EXPLAINABILITY",
             "A Buy, Hold, or Sell output without supporting information makes it difficult for users to understand the factors contributing to the decision."),
            ("4. FRAGMENTED INVESTMENT TOOLS",
             "Market analysis, portfolio information, alerts, and predictive insights are often presented through separate tools rather than a unified decision-support platform.")
        ]
        
        for title, desc in left_points:
            p_t = tf.add_paragraph()
            p_t.text = f"✕  {title}"
            p_t.font.name = FONT_MAIN
            p_t.font.size = Pt(9.5)
            p_t.font.bold = True
            p_t.font.color.rgb = RGBColor(252, 165, 165)
            p_t.space_before = Pt(7)
            
            p_d = tf.add_paragraph()
            p_d.text = desc
            p_d.font.name = FONT_MAIN
            p_d.font.size = Pt(8.5)
            p_d.font.bold = False
            p_d.font.color.rgb = TEXT_PRIMARY
            p_d.space_before = Pt(2)
            
        print("Updated Left Column.")
        
    # 2. RIGHT COLUMN: THE INVEST IQ ENGINEERING OBJECTIVE
    if right_tb and right_tb.has_text_frame:
        right_tb.left = Pt(508.5)
        right_tb.top = Pt(138.2)
        right_tb.width = Pt(375.8)
        right_tb.height = Pt(185.0)
        
        tf = right_tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.clear()
        
        p_head = tf.paragraphs[0]
        p_head.text = "THE INVEST IQ ENGINEERING OBJECTIVE"
        p_head.font.name = FONT_MAIN
        p_head.font.size = Pt(11)
        p_head.font.bold = True
        p_head.font.color.rgb = ACCENT_CYAN
        
        right_points = [
            ("HYBRID MULTI-MODEL INTELLIGENCE",
             "Combine LSTM, ARIMA, Random Forest, and XGBoost to capture complementary time-series and machine-learning signals from real market data."),
            ("REAL MARKET DATA INTEGRATION",
             "Process genuine market data from Yahoo Finance through structured feature engineering and technical indicators without synthetic price data."),
            ("AUXILIARY FINANCIAL SENTIMENT",
             "Use FinBERT to analyse relevant financial text and provide supplementary sentiment information alongside quantitative market analysis."),
            ("EXPLAINABLE DECISION SUPPORT",
             "Use the Decision Engine and SHAP-based explanations to generate transparent Buy, Hold, or Sell recommendations with supporting confidence information."),
            ("UNIFIED INVESTMENT PLATFORM",
             "Deliver market analysis, predictions, portfolios, watchlists, alerts, monitoring, and explanations through a single Next.js-based platform.")
        ]
        
        for title, desc in right_points:
            p_t = tf.add_paragraph()
            p_t.text = f"✓  {title}"
            p_t.font.name = FONT_MAIN
            p_t.font.size = Pt(8.5)
            p_t.font.bold = True
            p_t.font.color.rgb = ACCENT_TEAL
            p_t.space_before = Pt(2.5)
            
            p_d = tf.add_paragraph()
            p_d.text = desc
            p_d.font.name = FONT_MAIN
            p_d.font.size = Pt(7.5)
            p_d.font.bold = False
            p_d.font.color.rgb = TEXT_PRIMARY
            p_d.space_before = Pt(1)
            
        print("Updated Right Column.")
        
    # 3. BOTTOM VISUAL / ARCHITECTURE
    if old_pic is not None:
        elem = old_pic._element
        elem.getparent().remove(elem)
        print("Removed old Picture 15 from Slide 5.")
        
        pic_left = Pt(508.5)
        pic_top = Pt(332.0)
        pic_w = Pt(375.8)
        pic_h = Pt(375.8 * 544 / 1504) # ~135.9 pt
        
        new_pic = slide.shapes.add_picture(new_visual_path, pic_left, pic_top, pic_w, pic_h)
        print(f"Added new architecture visual: pos=({pic_left.pt:.1f}, {pic_top.pt:.1f}, {pic_w.pt:.1f}, {pic_h.pt:.1f})")
        
    prs.save(output_path)
    print(f"[SUCCESS] Saved updated presentation to {output_path}")

if __name__ == "__main__":
    src_pptx = "INVEST_IQ_Internal_1_Presentation.pptx"
    out_pptx = "test_updated_slide5.pptx"
    visual = r"scratch\slide5_arch_visual.png"
    update_slide5(src_pptx, out_pptx, visual)
