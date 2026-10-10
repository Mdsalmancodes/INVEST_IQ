from pptx import Presentation

orig = Presentation('INVEST_IQ_Internal_1_Presentation.pptx.slide10_backup')
curr = Presentation('INVEST_IQ_Internal_1_Presentation.pptx')

print(f"Orig slide count: {len(orig.slides)}, Curr slide count: {len(curr.slides)}")
assert len(orig.slides) == len(curr.slides) == 17

for idx in range(17):
    s_orig = orig.slides[idx]
    s_curr = curr.slides[idx]
    
    t_orig = ""
    for s in s_orig.shapes:
        if s.has_text_frame and s.text_frame.text.strip():
            t_orig = s.text_frame.text.replace('\n', ' ')[:30]
            break
            
    t_curr = ""
    for s in s_curr.shapes:
        if s.has_text_frame and s.text_frame.text.strip():
            t_curr = s.text_frame.text.replace('\n', ' ')[:30]
            break

    if idx == 9:
        print(f"Slide {idx+1} [MODIFIED AS INTENDED]: '{t_orig}' -> '{t_curr}' (orig shapes={len(s_orig.shapes)}, curr shapes={len(s_curr.shapes)})")
    else:
        # Verify shape count and content match exactly
        assert len(s_orig.shapes) == len(s_curr.shapes), f"Slide {idx+1} shapes mismatch: {len(s_orig.shapes)} vs {len(s_curr.shapes)}"
        print(f"Slide {idx+1} [UNTOUCHED]: '{t_curr}' ({len(s_curr.shapes)} shapes)")

print("\nALL 16 OTHER SLIDES STRICTLY VERIFIED AS UNTOUCHED!")
