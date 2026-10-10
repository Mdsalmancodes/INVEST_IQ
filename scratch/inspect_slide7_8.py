import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")

for s_idx in [6, 7]: # slide 7 is index 6, slide 8 is index 7
    slide = prs.slides[s_idx]
    print(f"\n=================== SLIDE {s_idx + 1} (index {s_idx}) ===================")
    print(f"Shapes count: {len(slide.shapes)}")
    for i, s in enumerate(slide.shapes):
        text_prev = ""
        if s.has_text_frame:
            text_prev = s.text_frame.text.replace("\n", " ")[:60]
        elif s.has_table:
            text_prev = f"Table {len(s.table.rows)}x{len(s.table.columns)}"
        print(f"[{i:02d}] {s.name:<25} type={s.shape_type:<15} l={s.left.pt:<6.1f} t={s.top.pt:<6.1f} w={s.width.pt:<6.1f} h={s.height.pt:<6.1f} text={text_prev!r}")
