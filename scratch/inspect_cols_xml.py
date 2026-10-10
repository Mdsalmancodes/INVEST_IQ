from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[12]
tbl = slide.shapes[11].table

for col_idx in [1, 2, 3]:
    print(f"\n--- Col {col_idx} XML ---")
    print(tbl.cell(1, col_idx)._tc.xml[:800])
