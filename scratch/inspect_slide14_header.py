from pptx import Presentation

prs = Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide = prs.slides[13]

for i in [1, 2, 4]:
    s = slide.shapes[i]
    print(f"Shape {i}: '{s.text_frame.text}'")
    for p in s.text_frame.paragraphs:
        print(f"  P: '{p.text}' font={p.font.name} size={p.font.size} color={p.font.color.rgb if p.font.color and p.font.color.type == 1 else 'theme'}")
