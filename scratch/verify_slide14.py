from pptx import Presentation
import sys

orig = Presentation(r"INVEST_IQ_Internal_1_Presentation.pptx.slide14_backup")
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
    if i != 13 and diff:
        print(f"  ERROR: Slide {i+1} was unexpectedly modified!")
        errors += 1

# Detailed check of Slide 14 (index 13)
s14 = curr.slides[13]
full_text = " ".join([shape.text_frame.text for shape in s14.shapes if shape.has_text_frame])
for shape in s14.shapes:
    if shape.has_table:
        full_text += " " + " ".join(c.text for row in shape.table.rows for c in row.cells)

print("\n--- SLIDE 14 INTEGRITY & ACCURACY VERIFICATION ---")

# Prohibited items check
prohibited = [
    "AAPL",
    "Prophet",
    "Phase-2 scheduled",
    "in progress",
    "future walk-forward",
    "Architecture E"
]
for p in prohibited:
    assert p.lower() not in full_text.lower(), f"Prohibited phrase '{p}' found in slide 14!"
    print(f"PASS: '{p}' is not present.")

# Assets and values check
expected_table = [
    ("RELIANCE.NS", "HOLD", "0.4674", "-0.0326", "0.0647"),
    ("TCS.NS", "HOLD", "0.4467", "-0.0533", "0.1032"),
    ("INFY.NS", "HOLD", "0.4560", "-0.0440", "0.0860"),
    ("HDFCBANK.NS", "HOLD", "0.4204", "-0.0796", "0.1539"),
    ("ICICIBANK.NS", "HOLD", "0.4364", "-0.0636", "0.1201"),
]
for asset, verdict, prob, delta, conf in expected_table:
    for item in [asset, verdict, prob, delta, conf]:
        assert item in full_text, f"Missing table value '{item}' in slide 14!"
print("PASS: All table assets, verdicts, and numeric values verified.")

# Model roles check
roles = [
    "Random Forest + XGBoost",
    "Directional classification signals",
    "LSTM + ARIMA",
    "Continuous return forecasts",
    "Decision Engine",
    "Weighted multi-model consensus and BUY / HOLD / SELL decision",
    "SHAP",
    "Tree-model feature explainability",
    "FinBERT",
    "Auxiliary financial sentiment analysis"
]
for r in roles:
    assert r in full_text, f"Missing role '{r}' in slide 14!"
print("PASS: All 5 production model roles verified.")

# Verification summary check
summary_bullets = [
    "5 production benchmark NSE assets tested",
    "Real historical OHLCV data used",
    "Active production model artifacts loaded",
    "Deterministic inference verified",
    "Consensus probabilities mathematically recomputed and matched exactly",
    "All five benchmark assets returned HOLD under the current production decision band"
]
for b in summary_bullets:
    assert b in full_text, f"Missing bullet '{b}' in slide 14!"
print("PASS: All validation summary bullets verified.")

# Title and subtitle check
assert "Model Validation & Baseline Results" in full_text
assert "Real-data inference verification across the five production benchmark assets" in full_text
print("PASS: Title and subtitle verified.")

if errors == 0:
    print("\nSUCCESS: Exactly Slide 14 was modified. Slides 1-13 and 15-17 are 100% IDENTICAL.")
else:
    print(f"\nFAILED with {errors} regression errors.")
    sys.exit(1)
