import pptx
from pptx.util import Pt
from pptx.dml.color import RGBColor

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide = prs.slides[5]
cell = slide.shapes[11].table.cell(0, 0)

tf = cell.text_frame
p = tf.paragraphs[0]
p.text = "Author & Paper"
p.font.name = "Segoe UI"
p.font.size = Pt(9.5)
p.font.bold = True
p.font.color.rgb = RGBColor(0, 240, 255)

print("Resulting cell XML:")
print(cell._tc.xml)
