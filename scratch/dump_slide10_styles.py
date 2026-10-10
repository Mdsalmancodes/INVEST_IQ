from pptx import Presentation
from pptx.dml.color import RGBColor

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[9]

for idx in [1, 2, 4, 11, 12, 13, 14, 16, 17, 18, 19, 21, 22, 23, 24]:
    s = slide.shapes[idx]
    print(f"\nShape [{idx}] {s.name} (left={s.left}, top={s.top}, width={s.width}, height={s.height})")
    tf = s.text_frame
    for p_idx, p in enumerate(tf.paragraphs):
        print(f"  P{p_idx}: align={p.alignment}, space_before={p.space_before}, space_after={p.space_after}, line_spacing={p.line_spacing}")
        for r_idx, r in enumerate(p.runs):
            font = r.font
            color = font.color.rgb if font.color and font.color.type == 1 else "None/Scheme"
            print(f"    R{r_idx}: '{r.text}' | font={font.name}, sz={font.size.pt if font.size else None}, bold={font.bold}, color={color}")
