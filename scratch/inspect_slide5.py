import pptx
import sys

# Ensure UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')

prs = pptx.Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[4]
for i, s in enumerate(slide.shapes):
    print(f"=== Shape {i}: {s.name} ({s.shape_type}) pos=({s.left.pt:.1f}, {s.top.pt:.1f}, {s.width.pt:.1f}, {s.height.pt:.1f}) ===")
    if s.has_text_frame:
        for p_idx, p in enumerate(s.text_frame.paragraphs):
            runs = [(r.text, r.font.name, r.font.size.pt if r.font.size else None, r.font.bold) for r in p.runs]
            print(f"  P{p_idx}: {repr(p.text)}")
            print(f"       runs: {runs}")
    elif s.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE:
        print(f"  Picture: size={len(s.image.blob)}, content_type={s.image.content_type}")
