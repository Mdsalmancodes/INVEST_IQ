import os
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Theme Colors
BG_OBSIDIAN = RGBColor(2, 7, 13)        # #02070D
BG_CARD = RGBColor(11, 19, 32)          # #0B1320
BORDER_SLATE = RGBColor(28, 44, 70)     # #1C2C46
BORDER_CYAN = RGBColor(0, 240, 255)     # #00F0FF

ACCENT_CYAN = RGBColor(0, 240, 255)     # #00F0FF
ACCENT_TEAL = RGBColor(0, 255, 194)     # #00FFC2
ACCENT_PURPLE = RGBColor(129, 140, 248) # #818CF8
TEXT_WHITE = RGBColor(248, 250, 252)    # #F8FAFC
TEXT_PRIMARY = RGBColor(226, 232, 240)  # #E2E8F0
TEXT_MUTED = RGBColor(148, 163, 184)    # #94A3B8

FONT_MAIN = "Segoe UI"

def update_presentation(input_path, output_path, new_diagram_path):
    prs = pptx.Presentation(input_path)
    
    # Slide 4 is index 3
    slide = prs.slides[3]
    
    print(f"Loaded {input_path}, modifying ONLY Slide 4 (index 3)...")
    
    # 1. Update Title (Shape 2: TextBox 3)
    # Original text: 'Introduction & Motivation'
    title_shape = None
    sub_shape = None
    s1_shape = None
    s2_shape = None
    s3_shape = None
    s4_shape = None
    old_pic_shape = None
    
    for s in slide.shapes:
        if s.name == "TextBox 3":
            title_shape = s
        elif s.name == "TextBox 5":
            sub_shape = s
        elif s.name == "TextBox 12":
            s1_shape = s
        elif s.name == "TextBox 14":
            s2_shape = s
        elif s.name == "TextBox 16":
            s3_shape = s
        elif s.name == "TextBox 19":
            s4_shape = s
        elif s.name == "Picture 18":
            old_pic_shape = s

    # Title
    if title_shape and title_shape.has_text_frame:
        tf = title_shape.text_frame
        p = tf.paragraphs[0]
        p.text = "Introduction & Motivation"
        p.font.name = FONT_MAIN
        p.font.size = Pt(22)
        p.font.bold = True
        p.font.color.rgb = TEXT_WHITE
        print("Updated Title.")
        
    # Subtitle
    if sub_shape and sub_shape.has_text_frame:
        tf = sub_shape.text_frame
        p = tf.paragraphs[0]
        p.text = "Why multi-model intelligence and explainable decision support are needed for stock-market analysis"
        p.font.name = FONT_MAIN
        p.font.size = Pt(11)
        p.font.bold = False
        p.font.color.rgb = TEXT_MUTED
        print("Updated Subtitle.")

    # Section 1: COMPLEX & DYNAMIC MARKETS
    if s1_shape and s1_shape.has_text_frame:
        tf = s1_shape.text_frame
        tf.clear()
        p0 = tf.paragraphs[0]
        p0.text = "COMPLEX & DYNAMIC MARKETS"
        p0.alignment = PP_ALIGN.CENTER
        p0.font.name = FONT_MAIN
        p0.font.size = Pt(12)
        p0.font.bold = True
        p0.font.color.rgb = ACCENT_CYAN
        
        p1 = tf.add_paragraph()
        p1.text = "Stock markets are influenced by changing price patterns, trends, volatility, and external information. Their non-linear behaviour makes reliable analysis difficult when relying on a single prediction approach."
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(9.5)
        p1.font.bold = False
        p1.font.color.rgb = TEXT_PRIMARY
        p1.space_before = Pt(4)
        print("Updated Section 1.")

    # Section 2: LIMITS OF SINGLE-MODEL PREDICTION
    if s2_shape and s2_shape.has_text_frame:
        tf = s2_shape.text_frame
        tf.clear()
        p0 = tf.paragraphs[0]
        p0.text = "LIMITS OF SINGLE-MODEL PREDICTION"
        p0.alignment = PP_ALIGN.CENTER
        p0.font.name = FONT_MAIN
        p0.font.size = Pt(12)
        p0.font.bold = True
        p0.font.color.rgb = ACCENT_TEAL
        
        p1 = tf.add_paragraph()
        p1.text = "Different models capture different characteristics of market data. A single model may miss important patterns, so INVEST IQ combines LSTM, ARIMA, Random Forest, and XGBoost to obtain complementary predictive signals."
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(9.5)
        p1.font.bold = False
        p1.font.color.rgb = TEXT_PRIMARY
        p1.space_before = Pt(4)
        print("Updated Section 2.")

    # Section 3: EXPLAINABLE DECISION SUPPORT
    if s3_shape and s3_shape.has_text_frame:
        tf = s3_shape.text_frame
        tf.clear()
        p0 = tf.paragraphs[0]
        p0.text = "EXPLAINABLE DECISION SUPPORT"
        p0.alignment = PP_ALIGN.CENTER
        p0.font.name = FONT_MAIN
        p0.font.size = Pt(12)
        p0.font.bold = True
        p0.font.color.rgb = ACCENT_PURPLE
        
        p1 = tf.add_paragraph()
        p1.text = "Investors need more than a Buy, Hold, or Sell output. INVEST IQ uses a Decision Engine and explainability mechanisms to make the generated signal more transparent and understandable."
        p1.font.name = FONT_MAIN
        p1.font.size = Pt(9.5)
        p1.font.bold = False
        p1.font.color.rgb = TEXT_PRIMARY
        p1.space_before = Pt(4)
        print("Updated Section 3.")

    # Section 4: Architecture Diagram & THE INVEST IQ END-TO-END PIPELINE
    # First, handle Diagram: Remove old Picture 18 and add new picture
    if old_pic_shape is not None:
        pic_left = old_pic_shape.left
        pic_top = old_pic_shape.top
        pic_width = old_pic_shape.width
        pic_height = old_pic_shape.height
        
        # Remove old picture element from parent shape tree
        elem = old_pic_shape._element
        elem.getparent().remove(elem)
        print("Removed old Picture 18 from Slide 4.")
        
        # New diagram aspect ratio: 1376 x 768 (~1.792:1)
        # Position cleanly inside card (card top=255.6pt, height=223.2pt, left=57.6pt)
        # Target height: 201.6pt (2.8 inches)
        # Width: 201.6 * (1376 / 768) = 361.2pt (~5.02 inches)
        # Target left: 68.0pt, top: 266.4pt
        new_w = Pt(368)
        new_h = Pt(368 * 768 / 1376)  # ~205.4pt
        new_top = Pt(264.5)
        new_left = Pt(68)
        
        new_pic = slide.shapes.add_picture(new_diagram_path, new_left, new_top, new_w, new_h)
        print(f"Added new architecture picture: pos=({new_left.pt:.1f}, {new_top.pt:.1f}, {new_w.pt:.1f}, {new_h.pt:.1f})")

    # Section 4 Text: THE INVEST IQ END-TO-END PIPELINE
    if s4_shape and s4_shape.has_text_frame:
        # Reposition and expand s4_shape to fit beside the diagram cleanly
        # Diagram right edge is at 68 + 368 = 436 pt.
        # Card right edge is at 57.6 + 844.8 = 902.4 pt.
        # We place text box at left=450 pt, top=260 pt, width=440 pt, height=215 pt.
        s4_shape.left = Pt(450)
        s4_shape.top = Pt(260)
        s4_shape.width = Pt(442)
        s4_shape.height = Pt(215)
        
        tf = s4_shape.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.clear()
        
        p_head = tf.paragraphs[0]
        p_head.text = "THE INVEST IQ END-TO-END PIPELINE"
        p_head.font.name = FONT_MAIN
        p_head.font.size = Pt(11)
        p_head.font.bold = True
        p_head.font.color.rgb = ACCENT_CYAN
        
        stages = [
            ("1. REAL MARKET DATA", "Market data is retrieved and prepared for analysis."),
            ("2. FEATURE ENGINEERING", "Historical prices are processed into structured features and technical indicators."),
            ("3. HYBRID MODEL INFERENCE", "LSTM and ARIMA provide time-series signals, while Random Forest and XGBoost provide machine-learning predictions."),
            ("4. AUXILIARY SENTIMENT ANALYSIS", "FinBERT analyses relevant financial text and provides supplementary sentiment insights."),
            ("5. DECISION ENGINE", "Model outputs are aggregated using weighted decision logic to generate the final Buy, Hold, or Sell signal."),
            ("6. EXPLAINABLE DASHBOARD", "The resulting signal, supporting market information, confidence information, and explanations are presented through the INVEST IQ interface.")
        ]
        
        for stage_title, stage_desc in stages:
            p = tf.add_paragraph()
            p.text = f"•  {stage_title}: "
            p.font.name = FONT_MAIN
            p.font.size = Pt(8.5)
            p.font.bold = True
            p.font.color.rgb = ACCENT_TEAL
            p.space_before = Pt(2.5)
            
            run = p.add_run()
            run.text = stage_desc
            run.font.name = FONT_MAIN
            run.font.size = Pt(8.5)
            run.font.bold = False
            run.font.color.rgb = TEXT_PRIMARY
            
        print("Updated Section 4 Pipeline stages.")
        
    prs.save(output_path)
    print(f"[SUCCESS] Saved updated presentation to {output_path}")

if __name__ == "__main__":
    src_pptx = "INVEST_IQ_Internal_1_Presentation.pptx"
    out_pptx = "test_updated.pptx"
    diagram = r"scratch\slide4_v1_architecture.png"
    update_presentation(src_pptx, out_pptx, diagram)
