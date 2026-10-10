from pptx import Presentation

prs = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')
slide = prs.slides[11]

for idx in [12, 13]: # Card 1 subtitle and bullets
    s = slide.shapes[idx]
    print(f"\nShape [{idx}] {s.name}:")
    for p in s.text_frame.paragraphs:
        for r in p.runs:
            c = r.font.color.rgb if r.font.color and r.font.color.type == 1 else "None"
            print(f"  Run: '{r.text}' | font={r.font.name}, sz={r.font.size.pt if r.font.size else None}, b={r.font.bold}, col={c}")
