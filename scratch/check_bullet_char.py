from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[9]
shape = slide.shapes[14] # TextBox 15
for p in shape.text_frame.paragraphs:
    print(repr(p.text))
