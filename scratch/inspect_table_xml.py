import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide = prs.slides[5]
table = slide.shapes[11].table

print("--- ROW 0 CELL 0 TEXT FRAME XML ---")
print(table.cell(0, 0).text_frame._txBody.xml)

print("\n--- ROW 1 CELL 0 TEXT FRAME XML ---")
print(table.cell(1, 0).text_frame._txBody.xml)

print("\n--- ROW 1 CELL 1 TEXT FRAME XML ---")
print(table.cell(1, 1).text_frame._txBody.xml)

print("\n--- ROW 1 CELL 2 TEXT FRAME XML ---")
print(table.cell(1, 2).text_frame._txBody.xml)

print("\n--- ROW 1 CELL 3 TEXT FRAME XML ---")
print(table.cell(1, 3).text_frame._txBody.xml)
