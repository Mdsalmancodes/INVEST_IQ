from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[11]

for idx in [11, 15, 19, 23, 27, 31]:
    s = slide.shapes[idx]
    print(f"\nShape [{idx}] {s.name}:")
    print(s._element.xml)
