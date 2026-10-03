from PIL import Image, ImageDraw, ImageFont
import os

# 1. Process Swagger Screenshot: crop cleanly
im_sw = Image.open('scratch/swagger_screenshot.png')
# im_sw is 1600x1100
crop_sw = im_sw.crop((0, 0, 1600, 950))
crop_sw.save('scratch/slide15_swagger.png')
print('Saved scratch/slide15_swagger.png')

# 2. Process Next.js AAPL UI: crop cleanly around the content card
im_ui = Image.open('scratch/nextjs_markets_aapl.png')
# im_ui is 1600x1000, content is in center-top
crop_ui = im_ui.crop((180, 20, 1420, 850))
crop_ui.save('scratch/slide15_nextjs_ui.png')
print('Saved scratch/slide15_nextjs_ui.png')

# 3. Create high-res terminal / JSON response viewer for AAPL prediction
w, h = 1240, 830
term = Image.new('RGB', (w, h), (11, 19, 32))
draw = ImageDraw.Draw(term)

# Draw terminal top bar
draw.rectangle([(0, 0), (w, 42)], fill=(18, 28, 45))
# Terminal dots
draw.ellipse([(16, 14), (30, 28)], fill=(255, 95, 86))
draw.ellipse([(38, 14), (52, 28)], fill=(255, 189, 46))
draw.ellipse([(60, 14), (74, 28)], fill=(39, 201, 63))

# Terminal title
title_text = 'GET /api/v1/ai/predict/AAPL  --  HTTP/1.1 200 OK  (Real Engine Run)'
draw.text((100, 12), title_text, fill=(160, 185, 210))

try:
    font = ImageFont.truetype('consola.ttf', 20)
except:
    font = ImageFont.load_default()

json_lines = [
    ('{', (255, 255, 255)),
    ('  "symbol": "AAPL",', (0, 240, 255)),
    ('  "status": "success",', (0, 255, 194)),
    ('  "base_price": 305.2600,', (255, 204, 0)),
    ('  "ensemble_prediction": {', (255, 255, 255)),
    ('    "target_horizon": "1d",', (160, 200, 255)),
    ('    "predicted_price": 313.1763,', (0, 255, 194)),
    ('    "ensemble_confidence": 0.5543,   // 55.43% confidence', (0, 240, 255)),
    ('    "verdict": "BUY",', (0, 255, 194)),
    ('    "data_quality": "partialEnsemble"', (255, 180, 50)),
    ('  },', (255, 255, 255)),
    ('  "member_models": [', (255, 255, 255)),
    ('    { "family": "lstm",    "pred": 313.18, "conf": 0.70, "weight": 0.22 },', (200, 220, 240)),
    ('    { "family": "arima",   "pred": 305.73, "conf": 0.65, "weight": 0.13 },', (200, 220, 240)),
    ('    { "family": "prophet", "pred": 323.68, "conf": 0.65, "weight": 0.16 },', (200, 220, 240)),
    ('    { "family": "rf",      "signal": "+0.43", "conf": 0.72, "weight": 0.24 },', (200, 220, 240)),
    ('    { "family": "xgboost", "signal": "+0.31", "conf": 0.65, "weight": 0.24 }', (200, 220, 240)),
    ('  ],', (255, 255, 255)),
    ('  "explainability": {', (255, 255, 255)),
    ('    "top_features": { "atr_14": +1.059, "rsi_14": +0.454, "macd_sig": -0.380 },', (255, 180, 100)),
    ('    "reasoning": "Verdict BUY from confidence-adjusted weighted ensemble votes",', (160, 210, 255)),
    ('    "excluded_models": ["finbert"],   // news_items = 0', (255, 95, 86)),
    ('    "timestamp": "2026-09-11T14:04:58.282220+00:00"', (130, 150, 175)),
    ('  }', (255, 255, 255)),
    ('}', (255, 255, 255))
]

y = 56
for line, col in json_lines:
    draw.text((26, y), line, fill=col, font=font)
    y += 29

draw.rectangle([(0, 0), (w-1, h-1)], outline=(0, 240, 255), width=2)
term.save('scratch/slide15_aapl_prediction.png')
print('Saved scratch/slide15_aapl_prediction.png')
