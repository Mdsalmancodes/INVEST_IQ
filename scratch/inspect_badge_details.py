from pptx import Presentation

prs = Presentation("INVEST_IQ_Internal_1_Presentation.pptx")
slide11 = prs.slides[10]

for s in slide11.shapes:
    if s.has_text_frame and s.text_frame.text.strip() == "VERIFIED":
        print(f"Name: {s.name}, pos: L={s.left}, T={s.top}, W={s.width}, H={s.height}")
        print(f"Fill: {s.fill.fore_color.rgb if s.fill and hasattr(s.fill, 'fore_color') else 'none'}")
        p = s.text_frame.paragraphs[0]
        r = p.runs[0]
        print(f"Font: {r.font.name}, size={r.font.size.pt if r.font.size else 'none'}, bold={r.font.bold}, color={r.font.color.rgb if hasattr(r.font, 'color') else 'none'}")
        break
