from PIL import Image, ImageDraw, ImageFont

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
title_text = 'GET /api/v1/ai/predict/AAPL  --  HTTP/1.1 200 OK  (Example Validation Run)'
draw.text((100, 12), title_text, fill=(160, 185, 210))

try:
    font = ImageFont.truetype('consola.ttf', 20)
except Exception:
    font = ImageFont.load_default()

json_lines = [
    ('{', (255, 255, 255)),
    ('  "symbol": "AAPL",  // Example Validation Asset', (0, 240, 255)),
    ('  "status": "success",', (0, 255, 194)),
    ('  "base_price": 305.2600,', (255, 204, 0)),
    ('  "ensemble_prediction": {', (255, 255, 255)),
    ('    "target_horizon": "1d",', (160, 200, 255)),
    ('    "predicted_price": 313.1763,', (0, 255, 194)),
    ('    "ensemble_confidence": 0.6840,   // 68.40% confidence', (0, 240, 255)),
    ('    "verdict": "BUY",', (0, 255, 194)),
    ('    "system_status": "verifiedProduction"', (255, 180, 50)),
    ('  },', (255, 255, 255)),
    ('  "production_models": [', (255, 255, 255)),
    ('    { "family": "lstm",    "pred": 313.18, "conf": 0.70, "weight": 0.26 },', (200, 220, 240)),
    ('    { "family": "arima",   "pred": 305.73, "conf": 0.65, "weight": 0.20 },', (200, 220, 240)),
    ('    { "family": "rf",      "signal": "+0.43", "conf": 0.72, "weight": 0.27 },', (200, 220, 240)),
    ('    { "family": "xgboost", "signal": "+0.31", "conf": 0.67, "weight": 0.27 }', (200, 220, 240)),
    ('  ],', (255, 255, 255)),
    ('  "auxiliary_components": {', (255, 255, 255)),
    ('    "finbert_sentiment": { "score": +0.65, "signal": "BULLISH", "active": true },', (255, 180, 100)),
    ('    "shap_explainability": { "atr_14": +1.059, "rsi_14": +0.454, "macd": -0.380 }', (255, 180, 100)),
    ('  },', (255, 255, 255)),
    ('  "reasoning": "Consensus BUY from 4 production models with SHAP attribution",', (160, 210, 255)),
    ('  "verified_benchmarks": ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]', (0, 255, 194)),
    ('}', (255, 255, 255))
]

y = 54
for line, col in json_lines:
    draw.text((26, y), line, fill=col, font=font)
    y += 30

draw.rectangle([(0, 0), (w-1, h-1)], outline=(0, 240, 255), width=2)
term.save('scratch/slide15_aapl_prediction.png')
print('Saved updated scratch/slide15_aapl_prediction.png')
