import pptx
import copy

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide = prs.slides[5]
table_shape = slide.shapes[11]
tbl = table_shape.table._tbl

print(f"Number of tr in tbl: {len(tbl.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}tr'))}")
print(f"Table rows in pptx: {len(table_shape.table.rows)}")

# Let's see what happens if we deepcopy one tr and append it
tr5 = tbl.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}tr')[-1]
new_tr = copy.deepcopy(tr5)
tbl.append(new_tr)

print(f"After append, Table rows in pptx: {len(table_shape.table.rows)}")
