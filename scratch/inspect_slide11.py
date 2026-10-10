from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[10] # Slide 11 (0-indexed)

print(f"Total shapes on Slide 11: {len(slide.shapes)}")
for i, s in enumerate(slide.shapes):
    txt = ""
    if s.has_text_frame:
        txt = " | ".join([p.text.strip() for p in s.text_frame.paragraphs if p.text.strip()])
    print(f"[{i:02d}] id={s.shape_id:02d}, name='{s.name}', type={s.shape_type}, left={s.left}, top={s.top}, w={s.width}, h={s.height}, text='{txt[:80]}'")
