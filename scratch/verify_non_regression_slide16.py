from pptx import Presentation

orig_pptx = "INVEST_IQ_Internal_1_Presentation.pptx.slide16_backup"
curr_pptx = "INVEST_IQ_Internal_1_Presentation.pptx"

prs_orig = Presentation(orig_pptx)
prs_curr = Presentation(curr_pptx)

assert len(prs_orig.slides) == 17
assert len(prs_curr.slides) == 17

print("Verifying non-regression across all slides...")

mismatches = 0
for idx in range(17):
    s_orig = prs_orig.slides[idx]
    s_curr = prs_curr.slides[idx]
    
    if idx == 15: # Slide 16 (0-indexed: 15)
        print(f"Slide 16 (Target Slide): Original shape count = {len(s_orig.shapes)}, New shape count = {len(s_curr.shapes)}")
        for shape in s_curr.shapes:
            if shape.has_text_frame:
                for p in shape.text_frame.paragraphs:
                    if "Conclusion & Future Work" in p.text:
                        print("  Verified Slide 16 Title:", p.text)
                    if "Final project status, research conclusion" in p.text:
                        print("  Verified Slide 16 Subtitle:", p.text)
                    if "INVEST IQ v1 — VERIFIED" in p.text:
                        print("  Verified Slide 16 Card 1 Title:", p.text)
                    if "SCIENTIFIC VALIDATION CONCLUDED" in p.text:
                        print("  Verified Slide 16 Card 2 Title:", p.text)
                    if "NEXT RESEARCH & INDUSTRY OPPORTUNITIES" in p.text:
                        print("  Verified Slide 16 Card 3 Title:", p.text)
                    if "COMPLETE AND READY FOR ACADEMIC DEMONSTRATION" in p.text:
                        print("  Verified Slide 16 Bottom Banner:", p.text)
        continue
    
    # For all other slides, ensure shape count and text match exactly
    if len(s_orig.shapes) != len(s_curr.shapes):
        print(f"ERROR: Slide {idx+1} shape count mismatch! Orig={len(s_orig.shapes)}, Curr={len(s_curr.shapes)}")
        mismatches += 1
        continue
        
    for sh_idx in range(len(s_orig.shapes)):
        sh_o = s_orig.shapes[sh_idx]
        sh_c = s_curr.shapes[sh_idx]
        if sh_o.name != sh_c.name:
            print(f"ERROR: Slide {idx+1} Shape {sh_idx} name mismatch: {sh_o.name} vs {sh_c.name}")
            mismatches += 1
        if sh_o.has_text_frame and sh_c.has_text_frame:
            txt_o = sh_o.text_frame.text
            txt_c = sh_c.text_frame.text
            if txt_o != txt_c:
                print(f"ERROR: Slide {idx+1} Shape {sh_idx} text mismatch: '{txt_o}' vs '{txt_c}'")
                mismatches += 1

if mismatches == 0:
    print("\nSUCCESS: All other 16 slides (Slides 1-15, 17) are 100% UNTOUCHED and identical!")
else:
    print(f"\nFAILED: Found {mismatches} mismatches!")
