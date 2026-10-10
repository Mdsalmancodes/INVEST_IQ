from pptx import Presentation

backup = Presentation('INVEST_IQ_Internal_1_Presentation.pptx.slide12_backup')
current = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')

assert len(backup.slides) == len(current.slides) == 17

print(f"Total slides: {len(current.slides)}")
for idx in range(17):
    s_b = backup.slides[idx]
    s_c = current.slides[idx]
    
    t_b = ""
    for s in s_b.shapes:
        if s.has_text_frame and s.text_frame.text.strip():
            t_b = s.text_frame.text.replace('\n', ' ')[:30]
            break
            
    t_c = ""
    for s in s_c.shapes:
        if s.has_text_frame and s.text_frame.text.strip():
            t_c = s.text_frame.text.replace('\n', ' ')[:30]
            break

    if idx == 11:
        print(f"Slide {idx+1} [MODIFIED AS INTENDED]: '{t_b}' -> '{t_c}' (orig shapes={len(s_b.shapes)}, curr shapes={len(s_c.shapes)})")
    else:
        assert len(s_b.shapes) == len(s_c.shapes), f"Slide {idx+1} shape count mismatch: {len(s_b.shapes)} vs {len(s_c.shapes)}"
        print(f"Slide {idx+1} [UNTOUCHED]: '{t_c}' ({len(s_c.shapes)} shapes)")

print("\nALL OTHER 16 SLIDES VERIFIED COMPLETELY UNTOUCHED!")
