from pptx import Presentation

prs = Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide16 = prs.slides[15] # Index 15 is Slide 16

print(f"Slide 16 shape count: {len(slide16.shapes)}")

for i, s in enumerate(slide16.shapes):
    print(f"\n--- Shape {i}: {s.name} ({s.shape_type}) ---")
    print(f"Position: L={s.left}, T={s.top}, W={s.width}, H={s.height}")
    if hasattr(s, "fill"):
        try:
            print(f"Fill: type={s.fill.type}, color={s.fill.fore_color.rgb if hasattr(s.fill, 'fore_color') and hasattr(s.fill.fore_color, 'rgb') else 'none'}")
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
            runs_txt = []
            for r in p.runs:
                font_name = r.font.name
                font_size = r.font.size.pt if r.font.size else None
                bold = r.font.bold
                color = r.font.color.rgb if hasattr(r.font, 'color') and hasattr(r.font.color, 'rgb') else None
                runs_txt.append(f"'{r.text}' ({font_name}, {font_size}pt, b={bold}, c={color})")
            p_full = "".join(r.text for r in p.runs) if p.runs else p.text
            print(f"  P{p_idx}: '{p_full}' | Runs: {', '.join(runs_txt)}")
