import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide = prs.slides[5]
table = slide.shapes[11].table

for r_idx in range(len(table.rows)):
    for c_idx in range(len(table.columns)):
        tcPr = table.cell(r_idx, c_idx)._tc.get_or_add_tcPr()
        borders = [child.tag.split('}')[-1] for child in tcPr if 'ln' in child.tag.lower()]
        if borders:
            print(f"Cell ({r_idx}, {c_idx}) has borders: {borders}")
            for b in tcPr:
                if 'ln' in b.tag.lower():
                    print(f"   {b.tag.split('}')[-1]}: {b.attrib}")
                    for sub in b:
                        print(f"      {sub.tag.split('}')[-1]}: {sub.attrib}")
            break
    if borders:
        break
else:
    print("No cell-level borders found in tcPr.")
    
# Let's also check table element tblPr
print("\n--- tblPr XML ---")
print(table._tbl.tblPr.xml)
