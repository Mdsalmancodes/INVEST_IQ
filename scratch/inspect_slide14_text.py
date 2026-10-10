from pptx import Presentation

prs = Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide = prs.slides[13]

for idx in range(10, len(slide.shapes)):
    s = slide.shapes[idx]
    print(f"--- Shape [{idx}] {s.name} ({s.shape_type}) ---")
    if s.has_text_frame:
        for p_idx, p in enumerate(s.text_frame.paragraphs):
            print(f"  P{p_idx}: {p.text}")
