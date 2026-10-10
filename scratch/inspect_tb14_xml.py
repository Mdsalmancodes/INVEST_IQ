import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide9 = prs.slides[8]
tb14 = slide9.shapes[13] # TextBox 14

print("--- TEXTBOX 14 (SOFTWARE SPECIFICATIONS) FULL XML ---")
print(tb14.text_frame._txBody.xml)
