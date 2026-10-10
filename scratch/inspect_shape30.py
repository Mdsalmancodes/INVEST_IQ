import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide8 = prs.slides[7]
r31 = slide8.shapes[30]
print("Shape 30 name:", r31.name)
print("Fill type:", r31.fill.type)
print("Line type:", r31.line.color.rgb if r31.line.fill.type == 1 else "no rgb line")
