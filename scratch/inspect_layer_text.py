import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide8 = prs.slides[7]
print("--- TextBox 13 (Layer Title) ---")
print(slide8.shapes[12].text_frame._txBody.xml)

print("\n--- TextBox 14 (Layer Description) ---")
print(slide8.shapes[13].text_frame._txBody.xml)
