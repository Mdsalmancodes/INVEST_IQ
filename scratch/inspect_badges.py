from pptx import Presentation

prs = Presentation("INVEST_IQ_Internal_1_Presentation.pptx")

for s_idx in [10, 11, 12, 13, 15]: # slides 11, 12, 13, 14, 16
    slide = prs.slides[s_idx]
    print(f"\n=================== SLIDE {s_idx+1} ===================")
    for shape in slide.shapes:
        if shape.has_text_frame:
            for p in shape.text_frame.paragraphs:
                txt = p.text.strip()
                if any(k in txt.upper() for k in ["VERIFIED", "STATUS", "COMPLETE", "PASS", "INTERNAL"]):
                    print(f"  Shape '{shape.name}': {txt}")
