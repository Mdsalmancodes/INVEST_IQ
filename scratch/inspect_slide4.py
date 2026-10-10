import pptx

prs = pptx.Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[3]
print(f"Slide dimensions: {prs.slide_width.pt} x {prs.slide_height.pt}")
for i, s in enumerate(slide.shapes):
    print(f"--- Shape {i}: {s.name} (id={s.shape_id}, type={s.shape_type}) ---")
    print(f"    Box: ({s.left.pt:.2f}, {s.top.pt:.2f}, {s.width.pt:.2f}, {s.height.pt:.2f})")
    if s.has_text_frame:
        print("    Text:")
        for p in s.text_frame.paragraphs:
            sb = p.space_before.pt if p.space_before else None
            print(f"      P: text={repr(p.text)}, align={p.alignment}, sb={sb}")
            for r in p.runs:
                c_rgb = None
                try:
                    if r.font.color and r.font.color.type == pptx.enum.dml.MSO_COLOR_TYPE.RGB:
                        c_rgb = str(r.font.color.rgb)
                except Exception:
                    pass
                fs = r.font.size.pt if r.font.size else None
                print(f"        Run: {repr(r.text)}, font={r.font.name}, size={fs}, bold={r.font.bold}, color={c_rgb}")
    elif s.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE:
        print(f"    Picture: {s.image.content_type}, size={len(s.image.blob)}")
