from pptx import Presentation

prs = Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide16 = prs.slides[15]

for i in range(11):
    s = slide16.shapes[i]
    txt = ""
    if s.has_text_frame:
        txt = " | ".join(p.text for p in s.text_frame.paragraphs if p.text.strip())
    print(f"Shape {i}: {s.name} ({s.shape_type}) -> {txt}")
