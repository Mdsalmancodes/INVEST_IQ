import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide7 = prs.slides[6]

print("--- LIMITATION BOX 3 (TextBox 32) ---")
print(slide7.shapes[31].text_frame._txBody.xml)

print("\n--- LIMITATION BOX 4 (TextBox 34) ---")
print(slide7.shapes[33].text_frame._txBody.xml)
