import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide7 = prs.slides[6]

print("--- SUBTITLE (TextBox 5) ---")
print(slide7.shapes[4].text_frame._txBody.xml)

print("\n--- PIPELINE BOX 1 (TextBox 14) ---")
print(slide7.shapes[13].text_frame._txBody.xml)

print("\n--- PIPELINE BOX 3 (TextBox 20) ---")
print(slide7.shapes[19].text_frame._txBody.xml)

print("\n--- LIMITATION BOX 1 (TextBox 28) ---")
print(slide7.shapes[27].text_frame._txBody.xml)

print("\n--- LIMITATION BOX 2 (TextBox 30) ---")
print(slide7.shapes[29].text_frame._txBody.xml)
