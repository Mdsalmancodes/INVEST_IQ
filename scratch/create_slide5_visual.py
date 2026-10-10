import os
from PIL import Image, ImageDraw, ImageFont

def draw_arrow_head(draw, pt, angle_dir='right', color=(0, 240, 255, 255), size=12):
    x, y = pt
    if angle_dir == 'right':
        pts = [(x, y), (x - size, y - size//2), (x - size, y + size//2)]
    elif angle_dir == 'down':
        pts = [(x, y), (x - size//2, y - size), (x + size//2, y - size)]
    elif angle_dir == 'left':
        pts = [(x, y), (x + size, y - size//2), (x + size, y + size//2)]
    draw.polygon(pts, fill=color)

def draw_checkmark(draw, x, y, size=14, color=(52, 211, 153, 255)):
    p1 = (x, y + size * 0.5)
    p2 = (x + size * 0.35, y + size * 0.85)
    p3 = (x + size, y + size * 0.15)
    draw.line([p1, p2], fill=color, width=3)
    draw.line([p2, p3], fill=color, width=3)

def create_slide5_architecture_visual(out_path):
    W = 1504
    H = 544
    img = Image.new('RGBA', (W, H), (8, 16, 28, 255)) # #08101C Deep Obsidian
    draw = ImageDraw.Draw(img)
    
    # Outer container border
    draw.rounded_rectangle([3, 3, W - 4, H - 4], radius=14, outline=(28, 44, 70, 255), width=2)
    # Glowing top accent line
    draw.line([30, 3, W - 30, 3], fill=(0, 240, 255, 220), width=3)
    
    # Fonts
    try:
        font_title = ImageFont.truetype("segoeuib.ttf", 22)
        font_subhead = ImageFont.truetype("segoeui.ttf", 18)
        font_head = ImageFont.truetype("segoeuib.ttf", 24)
        font_sub = ImageFont.truetype("segoeui.ttf", 19)
        font_aux = ImageFont.truetype("segoeui.ttf", 17)
        font_badge_h = ImageFont.truetype("segoeuib.ttf", 20)
        font_badge_b = ImageFont.truetype("segoeui.ttf", 17)
    except Exception:
        font_title = font_subhead = font_head = font_sub = font_aux = font_badge_h = font_badge_b = ImageFont.load_default()
        
    # Top header
    draw.text((36, 15), "PIPELINE ARCHITECTURE", fill=(0, 240, 255, 255), font=font_title)
    draw.text((305, 17), "• Multi-Model Synthesis & Explainable Decision Support", fill=(148, 163, 184, 255), font=font_subhead)

    # -------------------------------------------------------------
    # ROW 1 (Y: 58 to 166, Height: 108)
    # -------------------------------------------------------------
    # Box 1: REAL MARKET DATA (36 to 430)
    b1 = [36, 58, 430, 166]
    draw.rounded_rectangle(b1, radius=10, fill=(15, 26, 44, 255), outline=(0, 240, 255, 255), width=2)
    draw.text((b1[0] + 20, b1[1] + 18), "REAL MARKET DATA", fill=(248, 250, 252, 255), font=font_head)
    draw.text((b1[0] + 20, b1[1] + 56), "Yahoo Finance Live Bars", fill=(0, 255, 194, 255), font=font_sub)
    
    # Arrow 1 -> 2
    draw.line([434, 112, 474, 112], fill=(0, 240, 255, 255), width=3)
    draw_arrow_head(draw, (480, 112), 'right', (0, 240, 255, 255), size=14)
    
    # Box 2: FEATURE ENGINEERING (484 to 916)
    b2 = [484, 58, 916, 166]
    draw.rounded_rectangle(b2, radius=10, fill=(15, 26, 44, 255), outline=(0, 240, 255, 255), width=2)
    draw.text((b2[0] + 20, b2[1] + 18), "FEATURE ENGINEERING", fill=(248, 250, 252, 255), font=font_head)
    draw.text((b2[0] + 20, b2[1] + 56), "17 Technical & Return Signals", fill=(56, 189, 248, 255), font=font_sub)

    # Arrow 2 -> 3
    draw.line([920, 112, 960, 112], fill=(0, 240, 255, 255), width=3)
    draw_arrow_head(draw, (966, 112), 'right', (0, 240, 255, 255), size=14)

    # Box 3: PRODUCTION MODELS (970 to 1468)
    b3 = [970, 58, 1468, 166]
    draw.rounded_rectangle(b3, radius=10, fill=(15, 26, 44, 255), outline=(0, 255, 194, 255), width=2)
    draw.text((b3[0] + 20, b3[1] + 16), "PRODUCTION MODELS", fill=(0, 255, 194, 255), font=font_head)
    draw.text((b3[0] + 20, b3[1] + 54), "LSTM • ARIMA • RF • XGBoost", fill=(248, 250, 252, 255), font=font_head)

    # Connector from Box 3 down to Decision Engine
    # Drops from bottom of Box 3 at x=1219, y=166
    # Down to y=200, then left to x=760, then down to y=222
    draw.line([1219, 166, 1219, 200], fill=(0, 255, 194, 255), width=3)
    draw.line([1219, 200, 760, 200], fill=(0, 255, 194, 255), width=3)
    draw.line([760, 200, 760, 222], fill=(0, 255, 194, 255), width=3)
    draw_arrow_head(draw, (760, 226), 'down', (0, 255, 194, 255), size=14)
    draw.text((870, 175), "4-Model Consensus Signal", fill=(0, 255, 194, 255), font=font_aux)

    # -------------------------------------------------------------
    # ROW 2 (Y: 228 to 344, Height: 116)
    # -------------------------------------------------------------
    # Box 4: FinBERT (AUXILIARY) (36 to 450)
    b4 = [36, 228, 450, 344]
    draw.rounded_rectangle(b4, radius=10, fill=(24, 16, 42, 255), outline=(168, 85, 247, 255), width=2)
    draw.text((b4[0] + 20, b4[1] + 18), "FinBERT (AUXILIARY)", fill=(216, 180, 254, 255), font=font_head)
    draw.text((b4[0] + 20, b4[1] + 56), "Financial News & Text Sentiment", fill=(148, 163, 184, 255), font=font_sub)

    # Dashed Arrow from FinBERT to Decision Engine
    for dx in range(454, 514, 10):
        draw.line([dx, 285, min(dx + 6, 514), 285], fill=(168, 85, 247, 255), width=3)
    draw_arrow_head(draw, (520, 285), 'right', (168, 85, 247, 255), size=14)
    draw.text((436, 254), "Auxiliary", fill=(216, 180, 254, 255), font=font_aux)

    # Box 5: DECISION ENGINE (524 to 1010)
    b5 = [524, 228, 1010, 344]
    draw.rounded_rectangle(b5, radius=10, fill=(8, 30, 52, 255), outline=(0, 240, 255, 255), width=3)
    draw.text((b5[0] + 28, b5[1] + 18), "DECISION ENGINE", fill=(0, 240, 255, 255), font=font_head)
    draw.text((b5[0] + 28, b5[1] + 56), "Weighted Consensus & Logic", fill=(226, 232, 240, 255), font=font_sub)

    # Arrow 5 -> 6
    draw.line([1014, 285, 1074, 285], fill=(0, 240, 255, 255), width=3)
    draw_arrow_head(draw, (1080, 285), 'right', (0, 240, 255, 255), size=14)

    # Box 6: BUY / HOLD / SELL + EXPLANATION (1084 to 1468)
    b6 = [1084, 228, 1468, 344]
    draw.rounded_rectangle(b6, radius=10, fill=(10, 32, 30, 255), outline=(0, 255, 194, 255), width=2)
    draw.text((b6[0] + 20, b6[1] + 18), "BUY / HOLD / SELL", fill=(0, 255, 194, 255), font=font_head)
    draw.text((b6[0] + 20, b6[1] + 56), "+ SHAP Explainability", fill=(248, 250, 252, 255), font=font_sub)

    # -------------------------------------------------------------
    # ROW 3: Badges (Y: 374 to 516)
    # -------------------------------------------------------------
    # Badge 1
    p1 = [36, 374, 480, 516]
    draw.rounded_rectangle(p1, radius=8, fill=(6, 50, 40, 220), outline=(52, 211, 153, 255), width=1)
    draw_checkmark(draw, p1[0] + 18, p1[1] + 20, size=16, color=(52, 211, 153, 255))
    draw.text((p1[0] + 44, p1[1] + 18), "4 Production Models", fill=(52, 211, 153, 255), font=font_badge_h)
    draw.text((p1[0] + 44, p1[1] + 54), "LSTM • ARIMA • RF • XGBoost", fill=(226, 232, 240, 255), font=font_badge_b)
    draw.text((p1[0] + 44, p1[1] + 82), "Voting Numerical Consensus", fill=(148, 163, 184, 255), font=font_badge_b)

    # Badge 2
    p2 = [514, 374, 974, 516]
    draw.rounded_rectangle(p2, radius=8, fill=(18, 38, 75, 220), outline=(96, 165, 250, 255), width=1)
    draw_checkmark(draw, p2[0] + 18, p2[1] + 20, size=16, color=(96, 165, 250, 255))
    draw.text((p2[0] + 44, p2[1] + 18), "Decision Engine & SHAP", fill=(96, 165, 250, 255), font=font_badge_h)
    draw.text((p2[0] + 44, p2[1] + 54), "Confidence-Weighted Aggregation", fill=(226, 232, 240, 255), font=font_badge_b)
    draw.text((p2[0] + 44, p2[1] + 82), "Transparent Decision Support", fill=(148, 163, 184, 255), font=font_badge_b)

    # Badge 3
    p3 = [1008, 374, 1468, 516]
    draw.rounded_rectangle(p3, radius=8, fill=(35, 16, 50, 220), outline=(168, 85, 247, 255), width=1)
    draw_checkmark(draw, p3[0] + 18, p3[1] + 20, size=16, color=(216, 180, 254, 255))
    draw.text((p3[0] + 44, p3[1] + 18), "Auxiliary Sentiment", fill=(216, 180, 254, 255), font=font_badge_h)
    draw.text((p3[0] + 44, p3[1] + 54), "FinBERT Text Context Only", fill=(226, 232, 240, 255), font=font_badge_b)
    draw.text((p3[0] + 44, p3[1] + 82), "Non-Voting in Model Consensus", fill=(148, 163, 184, 255), font=font_badge_b)

    img.save(out_path, format="PNG")
    print("Successfully saved refined visual to", out_path)

if __name__ == "__main__":
    create_slide5_architecture_visual("scratch/slide5_arch_visual.png")
