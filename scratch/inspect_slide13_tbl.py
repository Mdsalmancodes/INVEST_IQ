from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[12]
tbl = slide.shapes[11].table

print(f"Rows: {len(tbl.rows)}, Cols: {len(tbl.columns)}")
col_widths = [c.width for c in tbl.columns]
print(f"Col widths: {col_widths} (total={sum(col_widths)})")
row_heights = [r.height for r in tbl.rows]
print(f"Row heights: {row_heights} (total={sum(row_heights)})")

for r_idx, row in enumerate(tbl.rows):
    row_vals = []
    for c_idx, cell in enumerate(row.cells):
        tf = cell.text_frame
        p = tf.paragraphs[0]
        font_name = p.runs[0].font.name if p.runs and p.runs[0].font else None
        font_sz = p.runs[0].font.size.pt if p.runs and p.runs[0].font and p.runs[0].font.size else None
        bold = p.runs[0].font.bold if p.runs and p.runs[0].font else None
        clr = p.runs[0].font.color.rgb if p.runs and p.runs[0].font and p.runs[0].font.color and p.runs[0].font.color.type == 1 else None
        row_vals.append((cell.text.strip(), font_name, font_sz, bold, str(clr)))
    print(f"\nRow {r_idx}:")
    for c_idx, val in enumerate(row_vals):
        print(f"  Col {c_idx}: {val}")
