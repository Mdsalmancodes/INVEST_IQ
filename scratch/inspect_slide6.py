import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide = prs.slides[5]
print(f"Slide shapes count: {len(slide.shapes)}")
for idx, s in enumerate(slide.shapes):
    print(f"[{idx}] name={s.name}, type={s.shape_type}, left={s.left.pt:.1f}, top={s.top.pt:.1f}, w={s.width.pt:.1f}, h={s.height.pt:.1f}")
    if s.has_text_frame:
        print(f"    text: {s.text_frame.text[:100]!r}")
    if s.has_table:
        print(f"    table: rows={len(s.table.rows)}, cols={len(s.table.columns)}")
        t = s.table
        for c_idx, col in enumerate(t.columns):
            print(f"      col {c_idx} width: {col.width.pt:.1f}")
        for r_idx, row in enumerate(t.rows):
            cells_text = [cell.text.replace('\n', ' ')[:30] for cell in row.cells]
            print(f"      row {r_idx} height: {row.height.pt:.1f} | {cells_text}")
