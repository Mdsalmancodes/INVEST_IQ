import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide8 = prs.slides[7]
b12 = slide8.shapes[11] # Rounded Rectangle 12

print("Badge 12 name:", b12.name)
print("Fill type:", b12.fill.type)
if b12.fill.type == 1:
    print("Fill color:", b12.fill.fore_color.rgb)
print("Line type:", b12.line.fill.type)
if b12.line.fill.type == 1:
    print("Line color:", b12.line.color.rgb)

if b12.has_text_frame:
    p = b12.text_frame.paragraphs[0]
    print("Text:", p.text)
    print("Font:", p.font.name, p.font.size.pt if p.font.size else None, p.font.bold)
    if p.font.color and p.font.color.type == 1:
        print("Font color:", p.font.color.rgb)
    print("XML:\n", b12.text_frame._txBody.xml)
