import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide9 = prs.slides[8]
tb12 = slide9.shapes[11]

print("--- TEXTBOX 12 (HARDWARE SPECIFICATIONS) XML ---")
print(tb12.text_frame._txBody.xml)
