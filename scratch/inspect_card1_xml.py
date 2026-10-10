import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide10 = prs.slides[9]

print("--- PILL BADGE 1 (Rounded Rectangle 12) ---")
b12 = slide10.shapes[11]
print("fill:", b12.fill.fore_color.rgb if b12.fill.type == 1 else "not solid")
print("line:", b12.line.color.rgb if b12.line.fill.type == 1 else "not solid")
print("text XML:\n", b12.text_frame._txBody.xml)

print("\n--- MAIN HEADING 1 (TextBox 13) ---")
print(slide10.shapes[12].text_frame._txBody.xml)

print("\n--- DESCRIPTION 1 (TextBox 14) ---")
print(slide10.shapes[13].text_frame._txBody.xml)

print("\n--- BULLETS 1 (TextBox 15) ---")
print(slide10.shapes[14].text_frame._txBody.xml)
