from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[9]

for idx in [1, 2, 4, 11, 12, 13, 14, 16, 17, 18, 19, 21, 22, 23, 24]:
    shape = slide.shapes[idx]
    print(f"\n--- Shape [{idx}] {shape.name} ---")
    if shape.has_text_frame:
        tf = shape.text_frame
        print(f"Margins: L={tf.margin_left}, R={tf.margin_right}, T={tf.margin_top}, B={tf.margin_bottom}, word_wrap={tf.word_wrap}")
        for p_idx, p in enumerate(tf.paragraphs):
            runs_info = []
            for r in p.runs:
                color_str = ""
                if r.font.color and r.font.color.type:
                    try:
                        color_str = f"rgb={r.font.color.rgb}"
                    except:
                        color_str = f"theme={r.font.color.theme_color}"
                runs_info.append(f"'{r.text}'(font={r.font.name}, size={r.font.size.pt if r.font.size else None}, b={r.font.bold}, col={color_str})")
            print(f"  P[{p_idx}]: lvl={p.level}, align={p.alignment}, runs={runs_info}")
