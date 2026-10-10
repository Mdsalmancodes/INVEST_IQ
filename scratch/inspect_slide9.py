import pptx

prs = pptx.Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide9 = prs.slides[8] # index 8 is Slide 9

print(f"Slide 9 shapes count: {len(slide9.shapes)}")
for i, s in enumerate(slide9.shapes):
    txt = ""
    if s.has_text_frame:
        txt = s.text_frame.text.replace("\n", " | ")[:90]
    print(f"[{i:02d}] {s.name:<25} type={s.shape_type:<15} l={s.left.pt:<6.1f} t={s.top.pt:<6.1f} w={s.width.pt:<6.1f} h={s.height.pt:<6.1f} text={txt!r}")
