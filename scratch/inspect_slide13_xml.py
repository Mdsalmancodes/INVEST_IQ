from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[12]
tbl = slide.shapes[11].table

print("--- Cell (0, 0) XML ---")
print(tbl.cell(0, 0)._tc.xml[:800])

print("\n--- Cell (0, 4) XML ---")
print(tbl.cell(0, 4)._tc.xml[:800])

print("\n--- Cell (1, 0) XML ---")
print(tbl.cell(1, 0)._tc.xml[:800])

print("\n--- Cell (1, 4) XML ---")
print(tbl.cell(1, 4)._tc.xml[:800])

print("\n--- Cell (8, 4) (IN PROGRESS) XML ---")
print(tbl.cell(8, 4)._tc.xml[:800])
