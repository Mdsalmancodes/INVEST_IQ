from pptx import Presentation
from pptx.util import Inches, Pt

prs = Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide = prs.slides[13] # Slide 14 is index 13

print(f"Slide 14 shapes count: {len(slide.shapes)}")
for idx, shape in enumerate(slide.shapes):
    name = shape.name
    stype = shape.shape_type
    left = shape.left
    top = shape.top
    width = shape.width
    height = shape.height
    text = ""
    if shape.has_text_frame:
        text = shape.text_frame.text[:60].replace("\n", " ")
    elif shape.has_table:
        text = f"TABLE {len(shape.table.rows)}x{len(shape.table.columns)}: " + " | ".join(c.text.replace("\n", " ") for c in shape.table.rows[0].cells)
    print(f"[{idx}] {name} | type={stype} | pos=({left},{top},{width},{height}) | text='{text}'")
