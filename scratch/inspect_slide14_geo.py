from pptx import Presentation

prs = Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide = prs.slides[13]

for i, s in enumerate(slide.shapes):
    print(f"Shape {i}: name='{s.name}', type={s.shape_type}, left={s.left}, top={s.top}, width={s.width}, height={s.height}")
