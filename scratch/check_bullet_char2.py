from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[9]
shape = slide.shapes[14]
first_char = shape.text_frame.paragraphs[0].text[0]
print(f"Char: {repr(first_char)}, ord: {ord(first_char)}, hex: {hex(ord(first_char))}")
