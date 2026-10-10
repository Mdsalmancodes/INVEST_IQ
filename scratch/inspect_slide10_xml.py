from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[9]

for idx in [11, 12, 13, 14, 24]:
    shape = slide.shapes[idx]
    print(f"\n================ Shape [{idx}] {shape.name} XML ================")
    print(shape._element.xml[:1500])
