import shutil
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

pptx_path = 'INVEST_IQ_Internal_1_Presentation.pptx'
backup_path = 'INVEST_IQ_Internal_1_Presentation.pptx.slide12_backup'

# 1. Create backup
shutil.copyfile(pptx_path, backup_path)
print(f"Created backup at {backup_path}")

prs = Presentation(pptx_path)
assert len(prs.slides) == 17, f"Expected 17 slides, got {len(prs.slides)}"

slide = prs.slides[11] # Slide 12 (0-indexed)

def update_card(title_shape, sub_shape, bullet_shape, title_text, title_color, sub_text, bullets):
    # Title
    tf_t = title_shape.text_frame
    tf_t.clear()
    p_t = tf_t.paragraphs[0]
    r_t = p_t.add_run()
    r_t.text = title_text
    r_t.font.name = "Segoe UI"
    r_t.font.size = Pt(11)
    r_t.font.bold = True
    r_t.font.color.rgb = title_color
    
    # Subtitle / Techs
    tf_s = sub_shape.text_frame
    tf_s.clear()
    p_s = tf_s.paragraphs[0]
    r_s = p_s.add_run()
    r_s.text = sub_text
    r_s.font.name = "Segoe UI"
    r_s.font.size = Pt(8)
    r_s.font.bold = True
    r_s.font.color.rgb = RGBColor(0xF8, 0xFA, 0xFC)
    
    # Bullets
    tf_b = bullet_shape.text_frame
    tf_b.clear()
    for idx, b in enumerate(bullets):
        p_b = tf_b.paragraphs[0] if idx == 0 else tf_b.add_paragraph()
        p_b.space_before = Pt(2.5)
        r_b = p_b.add_run()
        r_b.text = f"\u2022  {b}"
        r_b.font.name = "Segoe UI"
        r_b.font.size = Pt(8)
        r_b.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

# Card 1: FRONTEND ECOSYSTEM (shapes 11, 12, 13)
update_card(
    slide.shapes[11], slide.shapes[12], slide.shapes[13],
    "FRONTEND ECOSYSTEM",
    RGBColor(0x00, 0xF0, 0xFF), # Cyan
    "Next.js 15, React 19, TypeScript, Tailwind CSS, Lucide Icons, TradingView Lightweight Charts",
    [
        "Next.js 15 App Router architecture",
        "Tailwind CSS Obsidian/Cybernetic UI theme",
        "TypeScript type-safe application",
        "Interactive financial candlestick charts"
    ]
)

# Card 2: BACKEND ARCHITECTURE (shapes 15, 16, 17)
update_card(
    slide.shapes[15], slide.shapes[16], slide.shapes[17],
    "BACKEND ARCHITECTURE",
    RGBColor(0x00, 0xFF, 0xC2), # Mint/Teal
    "FastAPI, Python 3.11, Uvicorn ASGI, Pydantic v2, SQLAlchemy, asyncpg, Python-side services",
    [
        "Asynchronous REST APIs",
        "Dependency-injected service architecture",
        "Clean Architecture / domain separation",
        "OpenAPI specification and generated documentation"
    ]
)

# Card 3: DATA & PERSISTENCE (shapes 19, 20, 21)
update_card(
    slide.shapes[19], slide.shapes[20], slide.shapes[21],
    "DATA & PERSISTENCE",
    RGBColor(0x38, 0xBD, 0xF8), # Sky Blue
    "PostgreSQL 15 \u00b7 Redis 7 \u00b7 yfinance Market Data Integration \u00b7 Alembic",
    [
        "PostgreSQL relational persistence",
        "Redis caching and token revocation",
        "Real Yahoo Finance market-data ingestion",
        "Alembic database migrations"
    ]
)

# Card 4: AI & MACHINE LEARNING (shapes 23, 24, 25)
update_card(
    slide.shapes[23], slide.shapes[24], slide.shapes[25],
    "AI & MACHINE LEARNING",
    RGBColor(0x81, 0x8C, 0xF8), # Indigo
    "PyTorch \u00b7 scikit-learn \u00b7 XGBoost \u00b7 Statsmodels \u00b7 Hugging Face Transformers \u00b7 FinBERT \u00b7 SHAP",
    [
        "PyTorch LSTM recurrent neural network",
        "Random Forest and XGBoost classifiers",
        "Statsmodels ARIMA time-series forecasting",
        "FinBERT auxiliary financial sentiment analysis",
        "SHAP TreeExplainer model explainability"
    ]
)

# Card 5: DEVOPS & TESTING (shapes 27, 28, 29)
update_card(
    slide.shapes[27], slide.shapes[28], slide.shapes[29],
    "DEVOPS & TESTING",
    RGBColor(0xFB, 0xBF, 0x24), # Amber
    "Docker \u00b7 Docker Compose \u00b7 Git / GitHub \u00b7 Pytest \u00b7 Vitest \u00b7 ESLint \u00b7 TypeScript",
    [
        "Multi-container Docker environment",
        "Automated backend test suites",
        "Frontend component testing",
        "CI/CD-ready development workflow"
    ]
)

# Card 6: SECURITY & PROTOCOLS (shapes 31, 32, 33)
update_card(
    slide.shapes[31], slide.shapes[32], slide.shapes[33],
    "SECURITY & PROTOCOLS",
    RGBColor(0x00, 0xF0, 0xFF), # Cyan
    "Argon2 \u00b7 JWT \u00b7 RS256/secure token handling \u00b7 Redis token revocation \u00b7 CORS \u00b7 Pydantic validation",
    [
        "Secure password hashing",
        "JWT authentication and refresh rotation",
        "Redis-backed token revocation",
        "Strict CORS configuration",
        "Pydantic request validation and security controls"
    ]
)

prs.save(pptx_path)
print(f"Successfully updated Slide 12 in {pptx_path}!")
