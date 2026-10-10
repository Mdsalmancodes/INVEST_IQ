import pptx
from pptx.util import Pt
from pptx.dml.color import RGBColor

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide = prs.slides[5]
cell = slide.shapes[11].table.cell(1, 0)

tf = cell.text_frame
tf.text = "" # clears old runs

p = tf.paragraphs[0]
r0 = p.add_run()
r0.text = "Nelson et al. (2017)\n"
r0.font.name = "Segoe UI"
r0.font.size = Pt(8.5)
r0.font.bold = True
r0.font.color.rgb = RGBColor(248, 250, 252)

r1 = p.add_run()
r1.text = "Expert Systems with Applications"
r1.font.name = "Segoe UI"
r1.font.size = Pt(7.5)
r1.font.bold = False
r1.font.color.rgb = RGBColor(148, 163, 184)

print("Resulting Col 0 cell XML:")
print(cell._tc.xml)
