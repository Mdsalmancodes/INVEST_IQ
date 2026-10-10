import hashlib
import pptx

def get_slide_text(slide):
    texts = []
    for s in slide.shapes:
        if s.has_text_frame:
            texts.append((s.name, s.text))
    return texts

def get_slide_images(slide):
    images = []
    for s in slide.shapes:
        if s.shape_type == pptx.enum.shapes.MSO_SHAPE_TYPE.PICTURE:
            h = hashlib.sha256(s.image.blob).hexdigest()
            images.append((s.name, h, len(s.image.blob)))
    return images

def verify(orig_path, updated_path):
    orig = pptx.Presentation(orig_path)
    upd = pptx.Presentation(updated_path)
    
    assert len(orig.slides) == len(upd.slides), f"Slide count mismatch: {len(orig.slides)} vs {len(upd.slides)}"
    print(f"Total slides in both: {len(orig.slides)}")
    
    for idx in range(len(orig.slides)):
        if idx == 3:  # Slide 4
            print(f"\n--- Checking Slide {idx+1} (Modified Slide) ---")
            s = upd.slides[idx]
            full_text = ""
            for s_shape in s.shapes:
                if s_shape.has_text_frame:
                    full_text += s_shape.text + "\n"
            
            print(f"Slide 4 Shape count: {len(s.shapes)}")
            print("Verifying requirements on Slide 4:")
            
            # 1. Title
            assert "Introduction & Motivation" in full_text or "INTRODUCTION & MOTIVATION" in full_text
            print("  [PASS] Title present")
            
            # 2. Subtitle
            assert "Why multi-model intelligence and explainable decision support are needed for stock-market analysis" in full_text
            print("  [PASS] Subtitle present")
            
            # 3. Section 1
            assert "COMPLEX & DYNAMIC MARKETS" in full_text
            assert "Stock markets are influenced by changing price patterns, trends, volatility, and external information." in full_text
            print("  [PASS] Section 1 present")
            
            # 4. Section 2
            assert "LIMITS OF SINGLE-MODEL PREDICTION" in full_text
            assert "INVEST IQ combines LSTM, ARIMA, Random Forest, and XGBoost" in full_text
            print("  [PASS] Section 2 present")
            
            # 5. Section 3
            assert "EXPLAINABLE DECISION SUPPORT" in full_text
            assert "Investors need more than a Buy, Hold, or Sell output." in full_text
            print("  [PASS] Section 3 present")
            
            # 6. Section 4
            assert "THE INVEST IQ END-TO-END PIPELINE" in full_text
            assert "1. REAL MARKET DATA" in full_text
            assert "2. FEATURE ENGINEERING" in full_text
            assert "3. HYBRID MODEL INFERENCE" in full_text
            assert "4. AUXILIARY SENTIMENT ANALYSIS" in full_text
            assert "5. DECISION ENGINE" in full_text
            assert "6. EXPLAINABLE DASHBOARD" in full_text
            print("  [PASS] Section 4 six stages present")
            
            # 7. Check Prophet
            assert "PROPHET" not in full_text.upper(), "Prophet found in text of Slide 4!"
            print("  [PASS] Prophet completely absent from Slide 4 text")
            
            continue
            
        # For ALL OTHER slides:
        orig_s = orig.slides[idx]
        upd_s = upd.slides[idx]
        
        orig_texts = get_slide_text(orig_s)
        upd_texts = get_slide_text(upd_s)
        
        assert orig_texts == upd_texts, f"Slide {idx+1} text modified! Diff: {set(orig_texts) ^ set(upd_texts)}"
        
        orig_imgs = get_slide_images(orig_s)
        upd_imgs = get_slide_images(upd_s)
        assert orig_imgs == upd_imgs, f"Slide {idx+1} images modified!"
        
    print("\n[VERIFICATION COMPLETE] All other slides (1-3, 5-17) are 100% BYTE-FOR-BYTE IDENTICAL in text and images!")

if __name__ == "__main__":
    verify("INVEST_IQ_Internal_1_Presentation.pptx", "test_updated.pptx")
