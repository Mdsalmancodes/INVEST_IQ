import os
from PIL import Image, ImageDraw, ImageFont

def draw_arrow_head(draw, pt, angle_dir='down', color=(0, 240, 255, 255), size=12):
    x, y = pt
    if angle_dir == 'down':
        pts = [(x, y), (x - size//2, y - size), (x + size//2, y - size)]
    elif angle_dir == 'right':
        pts = [(x, y), (x - size, y - size//2), (x - size, y + size//2)]
    elif angle_dir == 'left':
        pts = [(x, y), (x + size, y - size//2), (x + size, y + size//2)]
    elif angle_dir == 'up':
        pts = [(x, y), (x - size//2, y + size), (x + size//2, y + size)]
    draw.polygon(pts, fill=color)

def draw_checkmark(draw, x, y, size=14, color=(52, 211, 153, 255)):
    p1 = (x, y + size * 0.5)
    p2 = (x + size * 0.35, y + size * 0.85)
    p3 = (x + size, y + size * 0.15)
    draw.line([p1, p2], fill=color, width=3)
    draw.line([p2, p3], fill=color, width=3)

def generate_slide8_visual(out_path):
    W = 1000
    H = 1100
    # Create dark obsidian canvas matching presentation card
    img = Image.new('RGBA', (W, H), (11, 19, 32, 255)) # #0B1320
    draw = ImageDraw.Draw(img)

    # Fonts
    try:
        f_title = ImageFont.truetype("segoeuib.ttf", 23)
        f_subhead = ImageFont.truetype("segoeui.ttf", 16)
        f_node_h = ImageFont.truetype("segoeuib.ttf", 20)
        f_node_sub = ImageFont.truetype("segoeui.ttf", 15)
        f_node_micro = ImageFont.truetype("segoeui.ttf", 14)
        f_tag = ImageFont.truetype("segoeuib.ttf", 13)
        f_foot_disc = ImageFont.truetype("segoeui.ttf", 14)
    except Exception:
        f_title = f_subhead = f_node_h = f_node_sub = f_node_micro = f_tag = f_foot_disc = ImageFont.load_default()

    # 1. Title Bar
    draw.text((36, 18), "INVEST IQ v1 PRODUCTION PIPELINE", fill=(0, 240, 255, 255), font=f_title)
    draw.text((36, 48), "Multi-Model Inference, Auxiliary Sentiment & SHAP Explainability", fill=(148, 163, 184, 255), font=f_subhead)
    draw.line([36, 74, W - 36, 74], fill=(28, 44, 70, 255), width=2)

    # ---------------------------------------------------------
    # NODE 1: REAL MARKET DATA (y = 86 to 154, h = 68)
    # ---------------------------------------------------------
    b1 = [120, 86, 880, 154]
    draw.rounded_rectangle(b1, radius=8, fill=(15, 26, 44, 255), outline=(0, 240, 255, 255), width=2)
    draw.text((b1[0] + 24, b1[1] + 12), "REAL MARKET DATA INGESTION", fill=(248, 250, 252, 255), font=f_node_h)
    draw.text((b1[0] + 24, b1[1] + 38), "Automated Yahoo Finance (yfinance) historical & live bars", fill=(0, 255, 194, 255), font=f_node_sub)
    # Status tag
    draw.rounded_rectangle([b1[2] - 110, b1[1] + 18, b1[2] - 20, b1[1] + 46], radius=4, fill=(6, 50, 40, 255), outline=(52, 211, 153, 255), width=1)
    draw.text((b1[2] - 98, b1[1] + 23), "VERIFIED", fill=(52, 211, 153, 255), font=f_tag)

    # Arrow 1 -> 2
    draw.line([500, 154, 500, 180], fill=(0, 240, 255, 255), width=2)
    draw_arrow_head(draw, (500, 183), 'down', (0, 240, 255, 255), size=10)

    # ---------------------------------------------------------
    # NODE 2: FEATURE ENGINEERING (y = 184 to 252, h = 68)
    # ---------------------------------------------------------
    b2 = [120, 184, 880, 252]
    draw.rounded_rectangle(b2, radius=8, fill=(15, 26, 44, 255), outline=(56, 189, 248, 255), width=2)
    draw.text((b2[0] + 24, b2[1] + 12), "FEATURE ENGINEERING PIPELINE", fill=(248, 250, 252, 255), font=f_node_h)
    draw.text((b2[0] + 24, b2[1] + 38), "17 Technical Indicators: RSI, MACD, BB, ATR, ADX, SMA, EMA, VWAP", fill=(148, 163, 184, 255), font=f_node_sub)
    draw.rounded_rectangle([b2[2] - 110, b2[1] + 18, b2[2] - 20, b2[1] + 46], radius=4, fill=(6, 50, 40, 255), outline=(52, 211, 153, 255), width=1)
    draw.text((b2[2] - 98, b2[1] + 23), "VERIFIED", fill=(52, 211, 153, 255), font=f_tag)

    # Branching arrows: from (500, 252) -> splits left to 285, right to 715
    draw.line([500, 252, 500, 274], fill=(0, 255, 194, 255), width=2)
    draw.line([285, 274, 715, 274], fill=(0, 255, 194, 255), width=2)
    draw.line([285, 274, 285, 296], fill=(0, 255, 194, 255), width=2)
    draw_arrow_head(draw, (285, 299), 'down', (0, 255, 194, 255), size=10)
    draw.line([715, 274, 715, 296], fill=(0, 255, 194, 255), width=2)
    draw_arrow_head(draw, (715, 299), 'down', (0, 255, 194, 255), size=10)

    # ---------------------------------------------------------
    # PARALLEL PRODUCTION MODELS (y = 300 to 425, h = 125)
    # ---------------------------------------------------------
    # Model Box Left: LSTM + ARIMA
    b3a = [36, 300, 480, 425]
    draw.rounded_rectangle(b3a, radius=8, fill=(13, 28, 48, 255), outline=(0, 255, 194, 255), width=2)
    draw.text((b3a[0] + 16, b3a[1] + 12), "CONTINUOUS FORECASTS", fill=(0, 255, 194, 255), font=f_tag)
    draw.text((b3a[0] + 16, b3a[1] + 34), "LSTM  +  ARIMA", fill=(248, 250, 252, 255), font=f_node_h)
    draw.text((b3a[0] + 16, b3a[1] + 66), "• PyTorch Deep Recurrent LSTM", fill=(226, 232, 240, 255), font=f_node_sub)
    draw.text((b3a[0] + 16, b3a[1] + 92), "• Statistical Autoregressive ARIMA", fill=(148, 163, 184, 255), font=f_node_sub)

    # Model Box Right: Random Forest + XGBoost
    b3b = [520, 300, 964, 425]
    draw.rounded_rectangle(b3b, radius=8, fill=(13, 28, 48, 255), outline=(0, 255, 194, 255), width=2)
    draw.text((b3b[0] + 16, b3b[1] + 12), "DIRECTIONAL CLASSIFICATION", fill=(0, 255, 194, 255), font=f_tag)
    draw.text((b3b[0] + 16, b3b[1] + 34), "RANDOM FOREST  +  XGBOOST", fill=(248, 250, 252, 255), font=f_node_h)
    draw.text((b3b[0] + 16, b3b[1] + 66), "• Non-linear Ensemble Bagging (RF)", fill=(226, 232, 240, 255), font=f_node_sub)
    draw.text((b3b[0] + 16, b3b[1] + 92), "• Gradient-Boosted Trees (XGBoost)", fill=(148, 163, 184, 255), font=f_node_sub)

    # Converging lines to Decision Engine
    draw.line([258, 425, 258, 452], fill=(0, 255, 194, 255), width=2)
    draw.line([258, 452, 335, 452], fill=(0, 255, 194, 255), width=2)
    draw.line([335, 452, 335, 474], fill=(0, 255, 194, 255), width=2)
    draw_arrow_head(draw, (335, 477), 'down', (0, 255, 194, 255), size=10)

    draw.line([742, 425, 742, 452], fill=(0, 255, 194, 255), width=2)
    draw.line([742, 452, 335, 452], fill=(0, 255, 194, 255), width=2)
    draw.text((365, 436), "4 Production Model Probabilities", fill=(0, 255, 194, 255), font=f_tag)

    # ---------------------------------------------------------
    # DECISION ENGINE & FINBERT (AUXILIARY) (y = 478 to 618, h = 140)
    # ---------------------------------------------------------
    # Decision Engine (Main left-center block: 36 to 595)
    b4 = [36, 478, 595, 618]
    draw.rounded_rectangle(b4, radius=8, fill=(8, 30, 52, 255), outline=(0, 240, 255, 255), width=3)
    draw.text((b4[0] + 20, b4[1] + 14), "DECISION ENGINE", fill=(0, 240, 255, 255), font=f_node_h)
    draw.text((b4[0] + 20, b4[1] + 44), "Weighted Consensus Matrix", fill=(248, 250, 252, 255), font=f_node_sub)
    draw.text((b4[0] + 20, b4[1] + 74), "• Aggregates 4 Production Models", fill=(226, 232, 240, 255), font=f_node_micro)
    draw.text((b4[0] + 20, b4[1] + 98), "• Confidence-Calibrated Decision Logic", fill=(148, 163, 184, 255), font=f_node_micro)

    # FinBERT Auxiliary Sentiment (Right block: 625 to 964)
    b5 = [625, 478, 964, 618]
    draw.rounded_rectangle(b5, radius=8, fill=(26, 16, 45, 255), outline=(192, 132, 252, 255), width=2)
    draw.text((b5[0] + 16, b5[1] + 14), "FINBERT SENTIMENT", fill=(216, 180, 254, 255), font=f_node_h)
    draw.text((b5[0] + 16, b5[1] + 42), "AUXILIARY COMPONENT", fill=(192, 132, 252, 255), font=f_tag)
    draw.text((b5[0] + 16, b5[1] + 70), "• Financial News Context Only", fill=(226, 232, 240, 255), font=f_node_micro)
    draw.text((b5[0] + 16, b5[1] + 96), "• Non-Voting in Model Weights", fill=(148, 163, 184, 255), font=f_node_micro)

    # Dashed arrow from FinBERT to Decision Engine
    for x_dash in range(620, 600, -6):
        draw.line([x_dash, 548, max(x_dash - 4, 600), 548], fill=(192, 132, 252, 255), width=2)
    draw_arrow_head(draw, (598, 548), 'left', (192, 132, 252, 255), size=8)

    # Arrow from Decision Engine down to Recommendation
    draw.line([315, 618, 315, 646], fill=(0, 240, 255, 255), width=2)
    draw_arrow_head(draw, (315, 649), 'down', (0, 240, 255, 255), size=10)

    # ---------------------------------------------------------
    # OUTPUT: BUY / HOLD / SELL (y = 650 to 740, h = 90)
    # ---------------------------------------------------------
    b6 = [120, 650, 880, 740]
    draw.rounded_rectangle(b6, radius=8, fill=(10, 36, 32, 255), outline=(52, 211, 153, 255), width=2)
    draw.text((b6[0] + 24, b6[1] + 14), "RECOMMENDATION OUTPUT:  BUY  /  HOLD  /  SELL", fill=(52, 211, 153, 255), font=f_node_h)
    draw.text((b6[0] + 24, b6[1] + 46), "Consensus signal calibrated with directional confidence scores & price targets", fill=(226, 232, 240, 255), font=f_node_sub)

    # Arrow from Output down to SHAP
    draw.line([500, 740, 500, 768], fill=(0, 240, 255, 255), width=2)
    draw_arrow_head(draw, (500, 771), 'down', (0, 240, 255, 255), size=10)

    # ---------------------------------------------------------
    # SHAP EXPLAINABILITY (y = 772 to 862, h = 90)
    # ---------------------------------------------------------
    b7 = [120, 772, 880, 862]
    draw.rounded_rectangle(b7, radius=8, fill=(15, 28, 48, 255), outline=(56, 189, 248, 255), width=2)
    draw.text((b7[0] + 24, b7[1] + 14), "SHAP EXPLAINABILITY LAYER", fill=(56, 189, 248, 255), font=f_node_h)
    draw.text((b7[0] + 24, b7[1] + 46), "Feature attribution & Shapley values for tree models (RF, XGBoost) transparency", fill=(226, 232, 240, 255), font=f_node_sub)

    # ---------------------------------------------------------
    # FOOTER SUMMARY CARD (y = 886 to 1060, h = 174)
    # ---------------------------------------------------------
    b_foot = [36, 886, 964, 1060]
    draw.rounded_rectangle(b_foot, radius=10, fill=(6, 14, 26, 255), outline=(28, 44, 70, 255), width=2)
    
    # 3 Pill Badges with drawn checkmarks
    p1 = [56, 904, 335, 964]
    draw.rounded_rectangle(p1, radius=6, fill=(8, 40, 32, 255), outline=(52, 211, 153, 255), width=1)
    draw_checkmark(draw, p1[0] + 14, p1[1] + 12, size=14, color=(52, 211, 153, 255))
    draw.text((p1[0] + 36, p1[1] + 10), "4 PRODUCTION MODELS", fill=(52, 211, 153, 255), font=f_tag)
    draw.text((p1[0] + 14, p1[1] + 34), "LSTM • ARIMA • RF • XGBoost", fill=(226, 232, 240, 255), font=f_node_micro)

    p2 = [355, 904, 645, 964]
    draw.rounded_rectangle(p2, radius=6, fill=(30, 16, 44, 255), outline=(192, 132, 252, 255), width=1)
    draw_checkmark(draw, p2[0] + 14, p2[1] + 12, size=14, color=(216, 180, 254, 255))
    draw.text((p2[0] + 36, p2[1] + 10), "AUXILIARY SENTIMENT", fill=(216, 180, 254, 255), font=f_tag)
    draw.text((p2[0] + 14, p2[1] + 34), "FinBERT Text Context Only", fill=(226, 232, 240, 255), font=f_node_micro)

    p3 = [665, 904, 944, 964]
    draw.rounded_rectangle(p3, radius=6, fill=(12, 32, 54, 255), outline=(56, 189, 248, 255), width=1)
    draw_checkmark(draw, p3[0] + 14, p3[1] + 12, size=14, color=(56, 189, 248, 255))
    draw.text((p3[0] + 36, p3[1] + 10), "EXPLAINABILITY ENGINE", fill=(56, 189, 248, 255), font=f_tag)
    draw.text((p3[0] + 14, p3[1] + 34), "SHAP Local & Global Impact", fill=(226, 232, 240, 255), font=f_node_micro)

    # Bottom disclaimer text
    draw.text((56, 988), "• Architecture accurately reflects production release v1 with zero Prophet dependencies.", fill=(148, 163, 184, 255), font=f_foot_disc)
    draw.text((56, 1018), "• FinBERT provides qualitative text polarity without skewing quantitative probability consensus.", fill=(148, 163, 184, 255), font=f_foot_disc)

    img.save(out_path, format="PNG")
    print("Successfully regenerated slide 8 visual at:", out_path)

if __name__ == "__main__":
    generate_slide8_visual("scratch/slide8_arch_visual.png")
