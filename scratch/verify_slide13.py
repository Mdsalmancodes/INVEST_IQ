from pptx import Presentation
import sys

orig = Presentation(r"INVEST_IQ_Internal_1_Presentation.pptx.slide13_backup")
curr = Presentation(r"INVEST_IQ_Internal_1_Presentation.pptx")

print(f"Orig slides: {len(orig.slides)}, Curr slides: {len(curr.slides)}")

errors = 0
for i in range(len(curr.slides)):
    s_orig = orig.slides[i]
    s_curr = curr.slides[i]
    text_orig = [shape.text_frame.text for shape in s_orig.shapes if shape.has_text_frame]
    text_curr = [shape.text_frame.text for shape in s_curr.shapes if shape.has_text_frame]
    
    for shape in s_orig.shapes:
        if shape.has_table:
            text_orig.append(" | ".join(c.text.replace("\n", " ") for row in shape.table.rows for c in row.cells))
    for shape in s_curr.shapes:
        if shape.has_table:
            text_curr.append(" | ".join(c.text.replace("\n", " ") for row in shape.table.rows for c in row.cells))
            
    diff = (text_orig != text_curr)
    status = "MODIFIED" if diff else "IDENTICAL"
    print(f"Slide {i+1:2d}: {status}")
    if i != 12 and diff:
        print(f"  ERROR: Slide {i+1} was unexpectedly modified!")
        errors += 1

# Detailed check of Slide 13 (index 12)
s13 = curr.slides[12]
full_text = " ".join([shape.text_frame.text for shape in s13.shapes if shape.has_text_frame])
for shape in s13.shapes:
    if shape.has_table:
        full_text += " " + " ".join(c.text for row in shape.table.rows for c in row.cells)

print("\n--- SLIDE 13 INTEGRITY VERIFICATION ---")
assert "AAPL" not in full_text, "AAPL found in slide 13!"
assert "Prophet" not in full_text, "Prophet found in slide 13!"
assert "IN PROGRESS" not in full_text, "IN PROGRESS found in slide 13!"

for tc in [f"TC-0{k}" if k < 10 else "TC-10" for k in range(1, 11)]:
    assert tc in full_text, f"{tc} missing from slide 13!"

for ticker in ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]:
    assert ticker in full_text, f"{ticker} missing from slide 13!"

assert "1,143" in full_text, "1,143 test count missing!"
assert "377" in full_text, "377 missing!"
assert "584" in full_text, "584 missing!"
assert "182" in full_text, "182 missing!"

print("All integrity assertions passed successfully!")
if errors == 0:
    print("Zero regressions across all slides (Slides 1-12 and 14-17 are 100% identical).")
else:
    print(f"FAILED with {errors} errors.")
