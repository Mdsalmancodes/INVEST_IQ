from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[9]

for idx in [10, 15, 20]:
    s = slide.shapes[idx]
    print(f"\nContainer [{idx}] {s.name}:")
    print(s._element.xml[:1000])
