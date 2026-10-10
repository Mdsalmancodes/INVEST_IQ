from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[12]
tbl_shape = slide.shapes[11]

print("Table shape XML (tblPr):")
print(tbl_shape._element.xml[:1200])
