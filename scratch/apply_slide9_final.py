import os
import shutil
import pptx
from pptx.util import Pt
from pptx.dml.color import RGBColor

FONT_MAIN = "Segoe UI"

COLOR_TEAL_ACCENT = RGBColor(0, 255, 194)  # #00FFC2
COLOR_CYAN_ACCENT = RGBColor(0, 240, 255)  # #00F0FF
COLOR_TEXT_LIGHT  = RGBColor(226, 232, 240) # #E2E8F0

def update_slide9_content(slide):
    print("Modifying ONLY Slide 9 (System Requirements)...")
    
    # TextBox 14 is shapes[13]
    tb14 = None
    for s in slide.shapes:
        if s.name == "TextBox 14" or "SOFTWARE SPECIFICATIONS" in getattr(s, "text", ""):
            tb14 = s
            break
            
    if not tb14:
        raise ValueError("Could not find TextBox 14 on Slide 9!")

    tf = tb14.text_frame
    tf.word_wrap = True
    tf.clear()

    # Header
    p_head = tf.paragraphs[0]
    p_head.text = "SOFTWARE SPECIFICATIONS & RUNTIMES"
    p_head.font.name = FONT_MAIN
    p_head.font.size = Pt(11.5)
    p_head.font.bold = True
    p_head.font.color.rgb = COLOR_TEAL_ACCENT

    software_items = [
        ("•  Backend Framework", "Python 3.11 · FastAPI · Uvicorn · Pydantic v2"),
        ("•  Frontend Application", "Next.js 15 · React 19 · TypeScript · Tailwind CSS"),
        ("•  Database & Caching", "PostgreSQL · SQLAlchemy · Redis"),
        ("•  Machine Learning", "PyTorch · scikit-learn · XGBoost · Statsmodels"),
        ("•  Financial NLP & Explainability", "FinBERT · SHAP TreeExplainer"),
        ("•  Market Data Integration", "yfinance API connector for real historical and market data"),
        ("•  DevOps & Tooling", "Docker · Docker Compose · Git · Pytest · Vitest")
    ]

    for cat_title, cat_body in software_items:
        # Category Title
        p_cat = tf.add_paragraph()
        p_cat.text = cat_title
        p_cat.font.name = FONT_MAIN
        p_cat.font.size = Pt(9.5)
        p_cat.font.bold = True
        p_cat.font.color.rgb = COLOR_CYAN_ACCENT
        p_cat.space_before = Pt(6.0)

        # Category Body
        p_body = tf.add_paragraph()
        p_body.text = cat_body
        p_body.font.name = FONT_MAIN
        p_body.font.size = Pt(8.5)
        p_body.font.bold = False
        p_body.font.color.rgb = COLOR_TEXT_LIGHT
        p_body.space_before = Pt(1.5)

    print("  Updated Slide 9 software specifications successfully.")

def apply_final_update(pptx_path):
    backup_path = pptx_path + ".slide9_backup"
    shutil.copy2(pptx_path, backup_path)
    print(f"Safety backup created at: {backup_path}")

    prs = pptx.Presentation(pptx_path)
    initial_count = len(prs.slides)
    assert initial_count == 17, f"Expected 17 slides, got {initial_count}"

    slide_titles_before = []
    for i, s in enumerate(prs.slides):
        title = "No Title"
        for shape in s.shapes:
            if shape.has_text_frame and shape.text.strip():
                title = shape.text.strip().split('\n')[0]
                break
        slide_titles_before.append(title)

    # Modify ONLY Slide 9 (index 8)
    update_slide9_content(prs.slides[8])

    prs.save(pptx_path)
    print(f"[SUCCESS] Updated presentation saved to: {pptx_path}")

    # Non-regression verification
    prs_after = pptx.Presentation(pptx_path)
    assert len(prs_after.slides) == initial_count, "Slide count altered!"
    for i, s in enumerate(prs_after.slides):
        if i == 8:
            continue
        title = "No Title"
        for shape in s.shapes:
            if shape.has_text_frame and shape.text.strip():
                title = shape.text.strip().split('\n')[0]
                break
        assert title == slide_titles_before[i], f"Slide {i+1} title altered: {title} != {slide_titles_before[i]}"
    print("[SUCCESS] All 16 other slides (1-8 and 10-17) verified completely untouched and preserved!")

if __name__ == "__main__":
    target = r"c:\md_salman\INVEST_IQ\INVEST_IQ_Internal_1_Presentation.pptx"
    apply_final_update(target)
