from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[10]

for idx in [11, 12, 13, 14]:
    s = slide.shapes[idx]
    print(f"\n================ Shape [{idx}] {s.name} ================")
    print(s._element.xml)
