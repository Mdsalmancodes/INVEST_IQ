import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide = prs.slides[5]
table_shape = slide.shapes[11]
table = table_shape.table

print(f"Table dimensions: left={table_shape.left.pt}, top={table_shape.top.pt}, w={table_shape.width.pt}, h={table_shape.height.pt}")

for r_idx in range(min(3, len(table.rows))):
    print(f"\n--- ROW {r_idx} (height={table.rows[r_idx].height.pt}) ---")
    for c_idx in range(len(table.columns)):
        cell = table.cell(r_idx, c_idx)
        print(f"  Col {c_idx} (w={table.columns[c_idx].width.pt}):")
        print(f"    margins: l={cell.margin_left.pt if cell.margin_left else None}, r={cell.margin_right.pt if cell.margin_right else None}, t={cell.margin_top.pt if cell.margin_top else None}, b={cell.margin_bottom.pt if cell.margin_bottom else None}")
        print(f"    vertical_anchor: {cell.vertical_anchor}")
        # check fill
        fill = cell.fill
        print(f"    fill type: {fill.type}")
        if fill.type == 1: # solid
            try:
                print(f"    fill color: {fill.fore_color.rgb}")
            except Exception as e:
                print(f"    fill color err: {e}")
        # check paragraphs
        for p_idx, p in enumerate(cell.text_frame.paragraphs):
            for run_idx, run in enumerate(p.runs):
                color = run.font.color.rgb if run.font.color and run.font.color.type == 1 else "no-rgb"
                print(f"    P{p_idx} R{run_idx}: text={run.text!r}, font={run.font.name}, size={run.font.size.pt if run.font.size else None}, bold={run.font.bold}, color={color}")
            if not p.runs:
                print(f"    P{p_idx} text={p.text!r}")

# Check borders if any via cell._tc
import xml.etree.ElementTree as ET
tcPr = table.cell(0, 0)._tc.get_or_add_tcPr()
print("\nCell 0,0 tcPr XML:")
print(tcPr.xml)
