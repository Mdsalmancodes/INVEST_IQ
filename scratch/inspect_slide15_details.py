from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE

prs = Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide = prs.slides[14]

print(f"Slide width: {prs.slide_width}, Slide height: {prs.slide_height}")
for i, s in enumerate(slide.shapes):
    print(f"\n--- Shape {i}: {s.name} ({s.shape_type}) ---")
    print(f"Position: left={s.left}, top={s.top}, width={s.width}, height={s.height}")
    if hasattr(s, "fill"):
        try:
            print(f"Fill: type={s.fill.type}, fore_color={s.fill.fore_color.rgb if hasattr(s.fill, 'fore_color') and hasattr(s.fill.fore_color, 'rgb') else 'none'}")
        except Exception as e:
            print(f"Fill err: {e}")
    if hasattr(s, "line"):
        try:
            print(f"Line: color={s.line.color.rgb if hasattr(s.line, 'color') and hasattr(s.line.color, 'rgb') else 'none'}, width={s.line.width}")
        except Exception as e:
            print(f"Line err: {e}")
    if s.has_text_frame:
        tf = s.text_frame
        print(f"TextFrame: margins L={tf.margin_left}, R={tf.margin_right}, T={tf.margin_top}, B={tf.margin_bottom}, word_wrap={tf.word_wrap}")
        for p_idx, p in enumerate(tf.paragraphs):
            for r_idx, r in enumerate(p.runs):
                font_name = r.font.name
                font_size = r.font.size.pt if r.font.size else None
                bold = r.font.bold
                color = r.font.color.rgb if hasattr(r.font, 'color') and hasattr(r.font.color, 'rgb') else None
                print(f"  P{p_idx} R{r_idx}: '{r.text}' | Font: {font_name} {font_size}pt, bold={bold}, color={color}")
