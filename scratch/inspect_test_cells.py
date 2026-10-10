import pptx

prs = pptx.Presentation("scratch/test_slide6.pptx")
slide = prs.slides[5]
table = slide.shapes[11].table

print("--- ROW 0 CELL 0 ---")
print(table.cell(0, 0)._tc.xml)

print("\n--- ROW 1 CELL 0 ---")
print(table.cell(1, 0)._tc.xml)

print("\n--- ROW 1 CELL 1 ---")
print(table.cell(1, 1)._tc.xml)
