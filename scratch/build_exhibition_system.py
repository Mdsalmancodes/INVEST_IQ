"""
build_exhibition_system.py
Complete generator for INVEST IQ Exhibition Cardboard Chart Assets:
- Generates 16 HD print-ready panels (300 DPI)
- Combines into a Master Landscape Cardboard Exhibition Poster (6-ft x 3.5-ft ratio, 7200x4200 px)
- Compiles into a Print-Ready Multi-Page PDF for physical cutout and cardboard assembly
Strictly adheres to:
- No Prophet anywhere
- Exact mathematical equations & verified system architecture
- Dark cybernetic HUD aesthetic (Dark Navy, Electric Cyan, Neon Purple, Clean White)
"""

import os
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.lines as lines
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Image as RLImage, PageBreak, Spacer, Paragraph
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

BASE_DIR = Path(r"c:\md_salman\INVEST_IQ")
OUT_DIR = BASE_DIR / "exhibition_chart_assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)
BRAIN_DIR = Path(r"C:\Users\MD SALMAN.A\.gemini\antigravity-ide\brain\ad7c1ce9-99ba-4b61-a12f-ede2de91900f")

BANNER_PATH = BRAIN_DIR / "invest_iq_header_banner_1792027029593.jpg"
SCREENSHOT_PATH = BRAIN_DIR / "invest_iq_homepage_1792026805840.png"
SCREENSHOT_SCROLLED = BRAIN_DIR / "invest_iq_scrolled_1_1792026825287.png"

# Color Palette (Cybernetic HUD)
BG_DARK = "#050814"
BG_CARD = "#0A1128"
BG_INNER = "#0D1838"
CYAN = "#00F2FE"
CYAN_GLOW = "#00C2CB"
PURPLE = "#8B5CF6"
PURPLE_GLOW = "#7928CA"
GREEN = "#10B981"
YELLOW = "#F59E0B"
RED = "#EF4444"
TEXT_WHITE = "#FFFFFF"
TEXT_MUTED = "#94A3B8"
TEXT_CYAN = "#38BDF8"

def create_base_panel(panel_num, title, section_name):
    fig, ax = plt.subplots(figsize=(10, 7.5), dpi=300)
    fig.patch.set_facecolor(BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Outer border with rounded rectangle
    border = patches.FancyBboxPatch(
        (2, 2), 96, 96,
        boxstyle="round,pad=0.5,rounding_size=2.5",
        facecolor=BG_CARD,
        edgecolor=CYAN,
        linewidth=2.2,
        zorder=1
    )
    ax.add_patch(border)

    # Header Card
    header = patches.FancyBboxPatch(
        (3, 87), 94, 10,
        boxstyle="round,pad=0.2,rounding_size=1.5",
        facecolor=BG_INNER,
        edgecolor=PURPLE,
        linewidth=1.5,
        zorder=2
    )
    ax.add_patch(header)

    ax.text(
        6, 94.2,
        f"SECTION: {section_name.upper()}  |  PANEL {panel_num:02d}",
        color=CYAN,
        fontsize=8.5,
        weight='bold',
        zorder=3
    )

    ax.text(
        6, 89.2,
        title.upper(),
        color=TEXT_WHITE,
        fontsize=12.5,
        weight='heavy',
        zorder=3
    )

    # Footer
    ax.text(
        5, 3.8,
        "INVEST IQ  •  VTU B.E. (AIML) 2026–2027  •  SAMPOORNA INSTITUTE OF TECHNOLOGY & RESEARCH",
        color=TEXT_MUTED,
        fontsize=7.5,
        weight='medium',
        zorder=3
    )

    return fig, ax

def add_box(ax, x, y, w, h, title="", subtitle="", color=BG_INNER, border=PURPLE, lw=1.2):
    box = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.3,rounding_size=1.5",
        facecolor=color,
        edgecolor=border,
        linewidth=lw,
        zorder=2
    )
    ax.add_patch(box)
    if title:
        ax.text(
            x + 2, y + h - 3.5,
            title.upper(),
            color=CYAN,
            fontsize=9.5,
            weight='bold',
            zorder=3
        )
    if subtitle:
        ax.text(
            x + 2, y + h - 6.5,
            subtitle,
            color=TEXT_MUTED,
            fontsize=7.5,
            weight='normal',
            zorder=3
        )
    return box

# ==============================================================================
# PANEL 01: TITLE & FUTURISTIC LOGO
# ==============================================================================
def gen_panel_01():
    fig, ax = create_base_panel(1, "Project Title & Institutional Credentials", "Overview & Identification")
    
    # Try embedding the generated banner
    if BANNER_PATH.exists():
        try:
            img = Image.open(BANNER_PATH)
            ax.imshow(img, extent=[5, 95, 45, 84], zorder=3, aspect='auto')
        except Exception as e:
            print("Error loading banner:", e)

    # Institutional Box
    add_box(ax, 5, 8, 90, 34, "Academic Credentials & Project Team", "VTU 2022 Scheme - Final Year Engineering Project", color="#09122C", border=CYAN, lw=1.5)
    
    cred_text = [
        ("PROJECT TITLE:", "INVEST IQ: An Intelligent Stock Market Prediction System Using Hybrid Machine Learning & Sentiment Analysis"),
        ("INSTITUTION:", "Sampoorna Institute of Technology and Research (SITAR), Ramanagara"),
        ("AFFILIATION:", "Visvesvaraya Technological University (VTU), Belagavi (2022 Scheme)"),
        ("DEPARTMENT:", "Computer Science and Engineering (Artificial Intelligence and Machine Learning)"),
        ("ACADEMIC YEAR:", "2026 – 2027  |  Major Project Work (22AIP85)"),
        ("PROJECT TEAM:", "Md Salman (1ST22AI027), Mohammed Rayan (1ST22AI031), Mohammed Yaseen (1ST22AI032)"),
        ("PROJECT GUIDE:", "Mrs. Rashmi S, Assistant Professor, Dept. of AIML, SITAR")
    ]
    
    y_pos = 35.5
    for label, val in cred_text:
        ax.text(7, y_pos, label, color=CYAN, fontsize=7.5, weight='bold', zorder=4)
        ax.text(23, y_pos, val, color=TEXT_WHITE, fontsize=7.5, weight='medium', zorder=4)
        y_pos -= 3.8
        
    out_path = OUT_DIR / "panel_01_title_logo.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# PANEL 02: PROBLEM STATEMENT & OBJECTIVES
# ==============================================================================
def gen_panel_02():
    fig, ax = create_base_panel(2, "Problem Statement & Project Objectives", "Left: Input & Processing")
    
    # Problem Statement Box
    add_box(ax, 5, 48, 90, 36, "1. The Core Problem in Financial Forecasting", "Limitations of Conventional Trading & Prediction Systems", border=RED)
    prob_items = [
        "• High Non-Stationarity & Regime Shifts: Financial time-series exhibit dynamic stochastic drift and fat-tailed volatility.",
        "• High Noise-to-Signal Ratio: Microstructure noise and speculative intraday swings mislead naive parametric models.",
        "• Single-Model Brittleness: Standalone LSTMs or statistical models fail catastrophically during unprecedented market events.",
        "• Emotional Sentiment Disconnect: Pure technical analysis ignores macroeconomic breaking news and executive disclosures.",
        "• The 'Black-Box' Trust Deficit: Deep learning models rarely provide the mathematical interpretability required by investors."
    ]
    y_pos = 75
    for item in prob_items:
        ax.text(7, y_pos, item, color="#FCA5A5", fontsize=7.8, weight='medium', zorder=3)
        y_pos -= 5.0
        
    # Project Objectives Box
    add_box(ax, 5, 8, 90, 37, "2. Key Engineering Objectives of INVEST IQ", "Multi-Paradigm Hybrid AI Architecture", border=GREEN)
    obj_items = [
        "1. Leakage-Free Data Ingestion: Ingest real-time OHLCV bars and financial news without lookahead bias.",
        "2. Multi-Timeframe Feature Engineering: Extract 17 indicators across trend, momentum, volatility, and volume dynamics.",
        "3. Multi-Paradigm Ensemble: Combine sequential deep learning (LSTM), statistical forecasting (ARIMA), and tree ensembles (RF, XGBoost).",
        "4. Domain-Specific Sentiment: Quantify financial news mood using a fine-tuned FinBERT transformer model.",
        "5. Explainable AI (XAI): Provide SHAP waterfall feature attributions for every investment recommendation.",
        "6. Calibrated Decision Engine: Arbitrate multi-model consensus, penalize dispersion, and output real-time reactive signals."
    ]
    y_pos = 36.5
    for item in obj_items:
        ax.text(7, y_pos, item, color="#6EE7B7", fontsize=7.6, weight='medium', zorder=3)
        y_pos -= 4.6
        
    out_path = OUT_DIR / "panel_02_problem_objectives.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# PANEL 03: REAL MARKET-DATA INPUT
# ==============================================================================
def gen_panel_03():
    fig, ax = create_base_panel(3, "Real Market-Data Ingestion Pipeline", "Left: Input & Processing")
    
    add_box(ax, 5, 52, 43, 32, "Data Sources & Ingestion", "Automated Live Market Feed", border=CYAN)
    ax.text(7, 76, "• Primary Feed: Yahoo Finance API (yfinance)\n• Secondary: NSE/BSE Historical CSV Data\n• Ingestion Mode: Asynchronous HTTP Streaming\n• Lookback Window: Dynamic 400 Trading Days\n• Data Granularity: Daily (1D) & Intraday Bars\n• Ticker Coverage: NIFTY 50 & US Bluechips", color=TEXT_WHITE, fontsize=7.5, va='top', zorder=3)
    
    add_box(ax, 52, 52, 43, 32, "Input Data Schema (OHLCV)", "Standardized Financial Matrix", border=CYAN)
    ax.text(54, 76, "• Timestamp: ISO-8601 UTC Market Date\n• Open (O): First recorded transaction price\n• High (H): Maximum session price\n• Low (L): Minimum session price\n• Close (C): Official settlement closing price\n• Adj Close: Corporate action adjusted settlement\n• Volume (V): Total number of shares transacted", color=TEXT_WHITE, fontsize=7.5, va='top', zorder=3)
    
    add_box(ax, 5, 8, 90, 41, "Temporal Integrity & Leakage Prevention Protocol", "Strict Chronological Partitioning", border=YELLOW)
    ax.text(7, 41, "CRITICAL REQUIREMENT: Complete prevention of lookahead bias during training and inference.", color=YELLOW, fontsize=8, weight='bold', zorder=3)
    
    # Schematic box of time partitioning
    timeline_y = 23
    ax.add_patch(patches.Rectangle((10, timeline_y), 45, 8, facecolor="#1E3A8A", edgecolor=CYAN, linewidth=1.5, zorder=3))
    ax.text(32.5, timeline_y + 4, "TRAINING WINDOW (Chronological)\nt = 1 to t = T_train", color=TEXT_WHITE, fontsize=7.5, ha='center', va='center', weight='bold', zorder=4)
    
    ax.add_patch(patches.Rectangle((57, timeline_y), 18, 8, facecolor="#4338CA", edgecolor=PURPLE, linewidth=1.5, zorder=3))
    ax.text(66, timeline_y + 4, "VALIDATION\nt = T_val", color=TEXT_WHITE, fontsize=7.5, ha='center', va='center', weight='bold', zorder=4)
    
    ax.add_patch(patches.Rectangle((77, timeline_y), 14, 8, facecolor="#065F46", edgecolor=GREEN, linewidth=1.5, zorder=3))
    ax.text(84, timeline_y + 4, "INFERENCE\nt = T_latest", color=TEXT_WHITE, fontsize=7.5, ha='center', va='center', weight='bold', zorder=4)
    
    ax.text(7, 13, "• Strict Sequence: t_train < t_val < t_test. Scalers fit exclusively on Training set.\n• Corporate Actions: Automatic handling of splits and dividends preserves continuous return properties.\n• Model Freshness Gate: Excludes model weights if market bars drift beyond the maximum staleness threshold.", color=TEXT_WHITE, fontsize=7.3, zorder=3)
    
    out_path = OUT_DIR / "panel_03_market_data.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# PANEL 04: DATA PREPROCESSING & FEATURE ENGINEERING
# ==============================================================================
def gen_panel_04():
    fig, ax = create_base_panel(4, "Data Preprocessing & Feature Pipeline", "Left: Input & Processing")
    
    add_box(ax, 5, 48, 43, 36, "Preprocessing Pipeline", "Data Cleaning & Normalization", border=CYAN)
    ax.text(7, 75, "1. Missing Value Imputation:\n   - Forward fill (ffill) for non-trading holidays\n   - Zero-fill for trading volume gaps\n2. Outlier Management:\n   - Rolling z-score & IQR winsorization\n   - Protects against flash crashes & bad ticks\n3. Feature Scaling:\n   - MinMaxScaler [0, 1] for LSTM inputs\n   - StandardScaler (μ=0, σ=1) for tree models\n   - Scalers serialized as versioned artifacts", color=TEXT_WHITE, fontsize=7.3, va='top', zorder=3)
    
    add_box(ax, 52, 48, 43, 36, "Dual Representation Tensors", "Multi-Paradigm Model Feeding", border=PURPLE)
    ax.text(54, 75, "1. Sequential Tensor (N x T x F):\n   - Lookback window T = 60 days\n   - F = 17 features per timestep\n   - Prepared for recurrent LSTM cell updates\n2. Tabular Feature Frame (N x F):\n   - Cross-sectional feature vectors at t\n   - Directly ingested by Random Forest & XGBoost\n3. Differenced Stationary Vector (N x 1):\n   - First-order differenced log prices for ARIMA", color=TEXT_WHITE, fontsize=7.3, va='top', zorder=3)
    
    add_box(ax, 5, 8, 90, 37, "End-to-End Feature Transformation Flow", "Deterministic Feature Engine", border=GREEN)
    
    # Flow diagram
    steps = [
        ("Raw OHLCV\nBars", 7, 18, 14, 15, "#1E3A8A"),
        ("Cleaning &\nImputation", 25, 18, 15, 15, "#1E40AF"),
        ("17 Technical\nIndicators", 44, 18, 16, 15, "#3730A3"),
        ("Leakage-Free\nScaling", 64, 18, 15, 15, "#4C1D95"),
        ("Model Ready\nTensors", 83, 18, 13, 15, "#065F46")
    ]
    for name, x, y, w, h, col in steps:
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2", facecolor=col, edgecolor=CYAN, linewidth=1.2, zorder=3))
        ax.text(x + w/2, y + h/2, name, color=TEXT_WHITE, fontsize=7.5, weight='bold', ha='center', va='center', zorder=4)
        
    for i in range(len(steps)-1):
        x1 = steps[i][1] + steps[i][3]
        x2 = steps[i+1][1]
        y_c = steps[i][2] + steps[i][4]/2
        ax.annotate("", xy=(x2, y_c), xytext=(x1, y_c), arrowprops=dict(arrowstyle="->", lw=1.8, color=CYAN), zorder=5)
        
    ax.text(7, 12, "Deterministic Reproducibility: Hash-verified preprocessing pipeline ensures zero train/test distribution skew.", color=TEXT_MUTED, fontsize=7.2, zorder=3)
    
    out_path = OUT_DIR / "panel_04_preprocessing.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# PANEL 05: TECHNICAL INDICATORS
# ==============================================================================
def gen_panel_05():
    fig, ax = create_base_panel(5, "Engineered Technical Indicators", "Left: Input & Processing")
    
    add_box(ax, 5, 48, 43, 36, "Trend Indicators", "Directional Market Momentum", border=CYAN)
    ax.text(7, 75, "• Simple Moving Average (SMA):\n   SMA_n(t) = (1/n) * Σ P(t - i)\n   Windows: 20-day, 50-day, 200-day\n• Exponential Moving Average (EMA):\n   EMA_t = α * P_t + (1 - α) * EMA_{t-1}\n   Windows: 12-day (fast), 26-day (slow)\n• Moving Average Convergence Divergence:\n   MACD Line = EMA_12 - EMA_26\n   Signal Line = EMA_9(MACD Line)\n   Histogram = MACD Line - Signal Line", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 52, 48, 43, 36, "Momentum & Volatility", "Oscillators & Price Range", border=PURPLE)
    ax.text(54, 75, "• Relative Strength Index (RSI_14):\n   RSI = 100 - [100 / (1 + RS)]\n   RS = Avg Gain / Avg Loss over 14 periods\n• Average True Range (ATR_14):\n   TR = max(H-L, |H - C_{t-1}|, |L - C_{t-1}|)\n   ATR = (1/14) * Σ TR_i\n• Bollinger Bands (BB_20, 2σ):\n   Upper/Lower = SMA_20 ± 2 * σ_20\n• Rate of Change (ROC_12):\n   ROC = [(P_t - P_{t-12}) / P_{t-12}] * 100", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 5, 8, 90, 37, "Volume Dynamics & Trend Strength", "Institutional Order Flow", border=GREEN)
    ax.text(7, 36, "• On-Balance Volume (OBV):\n   OBV_t = OBV_{t-1} + sgn(Close_t - Close_{t-1}) * Volume_t\n   Measures cumulative institutional buying/selling pressure independent of price magnitude.", color=TEXT_WHITE, fontsize=7.4, va='top', zorder=3)
    ax.text(7, 24, "• Volume-Weighted Average Price (VWAP):\n   VWAP = Σ(Price_typical * Volume) / Σ(Volume) where Price_typical = (High + Low + Close) / 3\n   Provides benchmark price for institutional execution efficiency.", color=TEXT_WHITE, fontsize=7.4, va='top', zorder=3)
    ax.text(7, 13, "• Average Directional Index (ADX_14):\n   Quantifies directional trend strength (values > 25 denote trending markets; < 20 denote range-bound regimes).", color=TEXT_WHITE, fontsize=7.4, va='top', zorder=3)
    
    out_path = OUT_DIR / "panel_05_technical_indicators.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# PANEL 06: LSTM ARCHITECTURE
# ==============================================================================
def gen_panel_06():
    fig, ax = create_base_panel(6, "LSTM Deep Recurrent Architecture", "Center: AI/ML Intelligence")
    
    add_box(ax, 5, 48, 43, 36, "Model Architecture & Hyperparameters", "Deep Sequential Network", border=CYAN)
    ax.text(7, 75, "• Network Type: Stacked 2-Layer LSTM\n• Input Dimensions: (Batch, 60 timesteps, 17 features)\n• Hidden State Size: h = 64 units\n• Regularization: Dropout (p = 0.20) between layers\n• Dense Projection: Fully connected output layer\n• Activation Functions: tanh (state), sigmoid (gates)\n• Optimizer: Adam (η = 10^-3, β1 = 0.9, β2 = 0.999)\n• Loss Function: Mean Squared Error (MSE)", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 52, 48, 43, 36, "Recurrent Gating Equations", "Mathematical Formulation", border=PURPLE)
    ax.text(54, 75, "1. Forget Gate:\n   f_t = σ(W_f · [h_{t-1}, x_t] + b_f)\n2. Input Gate & Candidate State:\n   i_t = σ(W_i · [h_{t-1}, x_t] + b_i)\n   C̃_t = tanh(W_c · [h_{t-1}, x_t] + b_c)\n3. Cell State Update:\n   C_t = f_t ⊙ C_{t-1} + i_t ⊙ C̃_t\n4. Output Gate & Hidden State:\n   o_t = σ(W_o · [h_{t-1}, x_t] + b_o)\n   h_t = o_t ⊙ tanh(C_t)", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 5, 8, 90, 37, "Sequential Memory & Information Flow", "Multi-Day Lookback Processing", border=GREEN)
    
    # Draw LSTM Cell schematic
    cx = 50
    cy = 24
    ax.add_patch(patches.FancyBboxPatch((20, 14), 60, 20, boxstyle="round,pad=0.3", facecolor="#09122C", edgecolor=CYAN, linewidth=1.5, zorder=3))
    
    ax.text(25, 29, "Input: x_t (17 Features)", color=CYAN, fontsize=7.5, weight='bold', zorder=4)
    ax.text(25, 23, "Previous State: h_{t-1}, C_{t-1}", color=TEXT_MUTED, fontsize=7.2, zorder=4)
    ax.text(25, 17, "Gates: [Forget, Input, Candidate, Output]", color=PURPLE, fontsize=7.2, weight='semibold', zorder=4)
    
    ax.text(55, 27, "Cell Memory: C_t (Long-Term)", color=GREEN, fontsize=7.5, weight='bold', zorder=4)
    ax.text(55, 21, "Hidden Vector: h_t (Short-Term)", color=YELLOW, fontsize=7.5, weight='bold', zorder=4)
    ax.text(55, 16, "Output: 1D, 7D, 30D Forecast Target", color=TEXT_WHITE, fontsize=7.2, zorder=4)
    
    out_path = OUT_DIR / "panel_06_lstm_architecture.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# PANEL 07: ARIMA FORECASTING
# ==============================================================================
def gen_panel_07():
    fig, ax = create_base_panel(7, "ARIMA Parametric Time-Series Model", "Center: AI/ML Intelligence")
    
    add_box(ax, 5, 48, 43, 36, "ARIMA(p, d, q) Foundations", "Classical Statistical Baseline", border=CYAN)
    ax.text(7, 75, "• AutoRegressive (p): Models relationship between an\n  observation and p lagged observations.\n• Integrated (d): Differencing order required to achieve\n  covariance stationarity.\n• Moving Average (q): Models dependency between an\n  observation and residual error from q lagged shocks.\n• Role in INVEST IQ: Serves as the rigorous linear\n  mean-reverting anchor to counter deep learning drift.", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 52, 48, 43, 36, "Mathematical Formulation", "Lag Polynomial Representation", border=PURPLE)
    ax.text(54, 75, "General Equation:\n  (1 - Σ_{i=1}^p φ_i L^i) (1 - L)^d y_t = c + (1 + Σ_{j=1}^q θ_j L^j) ε_t\n\nWhere:\n• L is the lag operator: L^k y_t = y_{t-k}\n• (1 - L)^d is the differencing operator of order d\n• φ_i are autoregressive parameters\n• θ_j are moving average parameters\n• ε_t ~ WN(0, σ^2) is Gaussian white noise", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 5, 8, 90, 37, "Statistical Validation Pipeline", "Stationarity & Parameter Selection", border=GREEN)
    ax.text(7, 36, "1. Stationarity Testing: Augmented Dickey-Fuller (ADF) test evaluates unit root presence. First-order differencing (d=1) confirms p-value < 0.05.", color=TEXT_WHITE, fontsize=7.4, va='top', zorder=3)
    ax.text(7, 26, "2. Hyperparameter Grid Search: Evaluates AIC and BIC over lag combinations (p ∈ [0, 5], q ∈ [0, 5]) to prevent overfitting.", color=TEXT_WHITE, fontsize=7.4, va='top', zorder=3)
    ax.text(7, 16, "3. Residual Diagnostics: Ljung-Box test confirms residuals exhibit zero autocorrelation, satisfying white noise conditions.", color=TEXT_WHITE, fontsize=7.4, va='top', zorder=3)
    
    out_path = OUT_DIR / "panel_07_arima_forecasting.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# PANEL 08: RANDOM FOREST MODEL
# ==============================================================================
def gen_panel_08():
    fig, ax = create_base_panel(8, "Random Forest Ensemble Classifier", "Center: AI/ML Intelligence")
    
    add_box(ax, 5, 48, 43, 36, "Bootstrap Aggregation (Bagging)", "Ensemble Learning Strategy", border=CYAN)
    ax.text(7, 75, "• Number of Trees: B = 100 decorrelated estimators\n• Subspace Sampling: m = √F random features per split\n• Bootstrap Sampling: Sampling with replacement\n  creates diverse training subsets (Out-Of-Bag evaluation)\n• Splitting Criterion: Gini Impurity reduction\n  I_G(p) = 1 - Σ_{k=1}^K p_k^2\n• Tree Depth: max_depth = 12 with min_samples_split = 5\n• Resilience: Highly resistant to overfitting & noise", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 52, 48, 43, 36, "Mathematical Aggregation & Calibration", "Platt Scaling & Probability Consensus", border=PURPLE)
    ax.text(54, 75, "1. Raw Ensemble Vote:\n   P̂_raw(y = 1 | x) = (1 / B) * Σ_{b=1}^B T_b(x)\n\n2. Probability Calibration (Platt Scaling):\n   P_cal = 1 / [1 + exp(A · f(x) + B)]\n   Where parameters A, B are fitted via cross-validation.\n\n3. Directional Signal Generation:\n   Signal_RF = 2 · (P_cal - 0.50) ∈ [-1.0, +1.0]", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 5, 8, 90, 37, "Forest Decision Architecture", "Feature Importance & Bagging Flow", border=GREEN)
    
    # Schematic of 3 trees voting
    tree_x = [15, 38, 61, 84]
    for i, tx in enumerate([15, 38, 61]):
        ax.add_patch(patches.FancyBboxPatch((tx - 6, 17), 16, 18, boxstyle="round,pad=0.2", facecolor="#09122C", edgecolor=CYAN, linewidth=1.2, zorder=3))
        ax.text(tx + 2, 31, f"Tree {i+1}", color=CYAN, fontsize=7.5, weight='bold', ha='center', zorder=4)
        ax.text(tx + 2, 25, f"Subset D_{i+1}\nm = √F features", color=TEXT_MUTED, fontsize=6.8, ha='center', zorder=4)
        ax.text(tx + 2, 19, f"Vote: P_{i+1}", color=YELLOW, fontsize=7.2, weight='semibold', ha='center', zorder=4)
        
    ax.add_patch(patches.FancyBboxPatch((74, 17), 19, 18, boxstyle="round,pad=0.2", facecolor="#1E3A8A", edgecolor=GREEN, linewidth=1.5, zorder=3))
    ax.text(83.5, 30, "Calibrated Output", color=TEXT_WHITE, fontsize=7.5, weight='bold', ha='center', zorder=4)
    ax.text(83.5, 24, "P_RF_calibrated", color=GREEN, fontsize=8, weight='bold', ha='center', zorder=4)
    ax.text(83.5, 19, "Weight = 0.30", color=CYAN, fontsize=7.2, ha='center', zorder=4)
    
    out_path = OUT_DIR / "panel_08_random_forest.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# PANEL 09: XGBOOST MODEL
# ==============================================================================
def gen_panel_09():
    fig, ax = create_base_panel(9, "XGBoost Gradient Boosted Trees", "Center: AI/ML Intelligence")
    
    add_box(ax, 5, 48, 43, 36, "Gradient Boosting Mechanics", "Sequential Residual Optimization", border=CYAN)
    ax.text(7, 75, "• Paradigm: Forward stagewise additive modeling\n• Shrinkage Learning Rate: η = 0.05\n• Max Tree Depth: max_depth = 6\n• Subsampling: subsample = 0.8, colsample_bytree = 0.8\n• Loss Function: Binary cross-entropy (logistic loss)\n• Weight in Ensemble: w_XGB = 0.35 (Primary Tabular)\n• Hardware Acceleration: Multi-threaded tree construction", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 52, 48, 43, 36, "Mathematical Objective & Regularization", "Second-Order Taylor Expansion", border=PURPLE)
    ax.text(54, 75, "1. Objective Function:\n   L^(t) = Σ_{i=1}^n l(y_i, ŷ_i^(t-1) + f_t(x_i)) + Ω(f_t)\n\n2. Structural Regularization Penalty:\n   Ω(f_t) = γ T + (1/2) λ Σ_{j=1}^T w_j^2\n\n3. Second-Order Approximation:\n   L̃^(t) ≈ Σ_{i=1}^n [g_i f_t(x_i) + (1/2) h_i f_t^2(x_i)] + Ω(f_t)\n   Where g_i = ∂_ŷ l and h_i = ∂²_ŷ l", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 5, 8, 90, 37, "Exact Greedy Split Finding & Scoring", "Gain Optimization & Pruning", border=GREEN)
    ax.text(7, 36, "• Split Gain Metric: Computes exact loss reduction before creating a branch split:\n   Gain = (1/2) * [ (G_L^2 / (H_L + λ)) + (G_R^2 / (H_R + λ)) - ((G_L + G_R)^2 / (H_L + H_R + λ)) ] - γ", color=TEXT_WHITE, fontsize=7.3, va='top', zorder=3)
    ax.text(7, 24, "• Regularization Term (γ): Serves as a pseudo-pruning threshold; splits are only allowed if Gain > 0.", color=TEXT_WHITE, fontsize=7.3, va='top', zorder=3)
    ax.text(7, 14, "• L2 Leaf Weight Penalty (λ): Dampens extreme leaf weights, preventing overreaction to anomalous volatility.", color=TEXT_WHITE, fontsize=7.3, va='top', zorder=3)
    
    out_path = OUT_DIR / "panel_09_xgboost_model.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# PANEL 10: FINBERT SENTIMENT ANALYSIS
# ==============================================================================
def gen_panel_10():
    fig, ax = create_base_panel(10, "FinBERT Financial Sentiment NLP", "Center: AI/ML Intelligence")
    
    add_box(ax, 5, 48, 43, 36, "Domain-Specific NLP Transformer", "Pre-Trained Financial Language Model", border=CYAN)
    ax.text(7, 75, "• Base Architecture: BERT (Bidirectional Encoder\n  Representations from Transformers)\n• Pre-Training Corpus: Financial PhraseBank & SEC filings\n• Transformer Layers: 12 Encoder Blocks\n• Self-Attention Heads: 12 Multi-Head Attentions\n• Hidden Dimension: d_model = 768\n• Parameters: 110 Million Weights\n• Domain Lexicon: Accurately contextualizes financial\n  terms (e.g. 'liability', 'hedging', 'margin')", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 52, 48, 43, 36, "Sentiment Polarity Scoring", "Mathematical Formulation", border=PURPLE)
    ax.text(54, 75, "1. Three-Class Softmax Output:\n   [P_positive, P_neutral, P_negative]\n   Where Σ P_k = 1.0\n\n2. Polarity Score S_sentiment ∈ [-1.0, +1.0]:\n   S = P(Positive) - P(Negative)\n\n3. Exponential Time-Decay Aggregation:\n   S_agg = Σ [ exp(-λ · Δt_i) · S_i ] / Σ exp(-λ · Δt_i)\n   Where Δt_i is hours elapsed since headline publication.", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 5, 8, 90, 37, "Headline Sentiment Ingestion Flow", "Contextual Attention Mapping", border=GREEN)
    
    # Visual pipeline for text
    ax.add_patch(patches.FancyBboxPatch((8, 20), 22, 16, boxstyle="round,pad=0.2", facecolor="#09122C", edgecolor=CYAN, linewidth=1.2, zorder=3))
    ax.text(19, 31, "Financial News", color=CYAN, fontsize=7.5, weight='bold', ha='center', zorder=4)
    ax.text(19, 23, "RSS Feeds & SEC\nDisclosures", color=TEXT_WHITE, fontsize=6.8, ha='center', zorder=4)
    
    ax.add_patch(patches.FancyBboxPatch((36, 20), 26, 16, boxstyle="round,pad=0.2", facecolor="#1E3A8A", edgecolor=PURPLE, linewidth=1.2, zorder=3))
    ax.text(49, 31, "FinBERT Transformer", color=TEXT_WHITE, fontsize=7.5, weight='bold', ha='center', zorder=4)
    ax.text(49, 23, "12-Layer Self-Attention\nFinancial Vocabulary", color=TEXT_MUTED, fontsize=6.8, ha='center', zorder=4)
    
    ax.add_patch(patches.FancyBboxPatch((68, 20), 24, 16, boxstyle="round,pad=0.2", facecolor="#065F46", edgecolor=GREEN, linewidth=1.2, zorder=3))
    ax.text(80, 31, "Sentiment Score", color=TEXT_WHITE, fontsize=7.5, weight='bold', ha='center', zorder=4)
    ax.text(80, 23, "Polarity S ∈ [-1, +1]\nConfidence Metric", color=GREEN, fontsize=6.8, ha='center', weight='semibold', zorder=4)
    
    ax.annotate("", xy=(36, 28), xytext=(30, 28), arrowprops=dict(arrowstyle="->", lw=1.8, color=CYAN), zorder=5)
    ax.annotate("", xy=(68, 28), xytext=(62, 28), arrowprops=dict(arrowstyle="->", lw=1.8, color=CYAN), zorder=5)
    
    ax.text(7, 13, "Exclusion Fallback: When breaking news is absent (news_texts=[]), sentiment defaults to 0.0 without crashing.", color=TEXT_MUTED, fontsize=7.2, zorder=3)
    
    out_path = OUT_DIR / "panel_10_finbert_sentiment.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# PANEL 11: AI DECISION ENGINE
# ==============================================================================
def gen_panel_11():
    fig, ax = create_base_panel(11, "Hybrid AI Decision Engine", "Center: AI/ML Intelligence")
    
    add_box(ax, 5, 48, 43, 36, "Consensus Weighting & Delta", "Calibrated Probability Arbitration", border=CYAN)
    ax.text(7, 75, "• Base Model Weights:\n   - Random Forest: w = 0.30\n   - XGBoost: w = 0.35\n   - LSTM: w = 0.20\n   - ARIMA: w = 0.15\n• Weight Renormalization: Σ_{i ∈ Active} w_i' = 1.0\n• Consensus Probability:\n   P_consensus = Σ w_i' · P_i^calibrated\n• Decision Delta:\n   Δ = P_consensus - 0.50", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 52, 48, 43, 36, "Dispersion Confidence & Thresholds", "Risk-Penalized Conviction Metric", border=PURPLE)
    ax.text(54, 75, "• Model Dispersion (Variance of Votes):\n   D = √[ Σ w_i' · (P_i - P_consensus)² ]\n• Calibrated Confidence C ∈ [0.0, 1.0]:\n   C = 2 · |Δ| · (1 - D)\n• Three-Way Verdict Rules:\n   - BUY: Δ > +0.10 (P_consensus > 0.60)\n   - SELL: Δ < -0.10 (P_consensus < 0.40)\n   - HOLD: -0.10 ≤ Δ ≤ +0.10", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 5, 8, 90, 37, "Soft Divergence Filter & Diagnostic Logging", "Institutional Governance Layer", border=YELLOW)
    ax.text(7, 36, "• Soft Divergence Warning: Automatically flags if consensus direction contradicts the short-term price forecast:\n   - Warning emitted if Verdict == BUY and 1-Day Price Return < 0\n   - Warning emitted if Verdict == SELL and 1-Day Price Return > 0\n   - Preserves signal integrity while warning traders of potential volatility traps.", color=TEXT_WHITE, fontsize=7.3, va='top', zorder=3)
    ax.text(7, 21, "• Graceful Fallback Guarantee: If zero fresh quantitative models pass the freshness gate, the Decision Engine\n  emits a neutral HOLD recommendation (C=0.0) with diagnostic warnings, eliminating unhandled 500 exceptions.", color=TEXT_WHITE, fontsize=7.3, va='top', zorder=3)
    ax.text(7, 12, "• High-Audit Transparency: Every decision outputs full lineage, member signals, dispersion, and delta.", color=TEXT_MUTED, fontsize=7.2, zorder=3)
    
    out_path = OUT_DIR / "panel_11_decision_engine.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# PANEL 12: EXPLAINABLE AI & SHAP
# ==============================================================================
def gen_panel_12():
    fig, ax = create_base_panel(12, "Explainable AI (SHAP Waterfall)", "Right: Results & Application")
    
    add_box(ax, 5, 52, 43, 32, "Shapley Value Game Theory", "Axiomatic Attribution Foundation", border=CYAN)
    ax.text(7, 76, "• Game-Theoretic Origin: Lloyd Shapley (1953)\n• Additive Feature Attribution:\n  φ_i = Σ [ |S|!(|F| - |S| - 1)! / |F|! ] · [f(S ∪ {i}) - f(S)]\n• Efficiency Axiom:\n  f(x) = φ_0 + Σ_{i=1}^M φ_i\n• Local Accuracy: Explains specific prediction instance\n• Consistency: Monotonic gain guarantees fairness", color=TEXT_WHITE, fontsize=7.1, va='top', zorder=3)
    
    add_box(ax, 52, 52, 43, 32, "Top Feature Impact Attribution", "Relative Signal Weightings", border=PURPLE)
    features = [
        ("On-Balance Volume (OBV)", "+0.403", "Bullish volume inflow", GREEN),
        ("MACD Signal Line", "+0.257", "Bullish momentum crossover", GREEN),
        ("ARIMA 1-Day Probability", "-0.180", "Mean-reversion drag", RED),
        ("12-Day Exponential MA", "+0.177", "Short-term trend support", GREEN),
        ("Average True Range (ATR)", "-0.121", "Elevated volatility penalty", RED)
    ]
    y_pos = 76
    for name, val, desc, col in features:
        ax.text(54, y_pos, f"• {name}:", color=TEXT_WHITE, fontsize=7.0, weight='bold', zorder=3)
        ax.text(85, y_pos, val, color=col, fontsize=7.2, weight='heavy', zorder=3)
        y_pos -= 5.0
        
    add_box(ax, 5, 8, 90, 41, "SHAP Waterfall Force Vector Diagram", "Visual Decomposition of Recommendation", border=GREEN)
    
    # Draw mini waterfall diagram
    bars = [
        ("Base Price (1174.60)", 0.0, 10, "#475569"),
        ("+ OBV (+0.40)", 0.40, 26, GREEN),
        ("+ MACD (+0.26)", 0.26, 42, GREEN),
        ("- ARIMA (-0.18)", -0.18, 58, RED),
        ("+ EMA_12 (+0.18)", 0.18, 74, GREEN),
        ("- ATR (-0.12)", -0.12, 90, RED)
    ]
    ax.text(7, 41, "Waterfall Attribution: Quantifies exact marginal contribution of each technical indicator to the final verdict.", color=CYAN, fontsize=7.5, weight='bold', zorder=3)
    
    # Horizontal bar plot inside
    y_b = 32
    for name, delta, _, col in [("OBV Spike", 0.40, "", GREEN), ("MACD Cross", 0.26, "", GREEN), ("EMA_12 Support", 0.18, "", GREEN), ("ARIMA Drag", -0.18, "", RED), ("ATR Volatility", -0.12, "", RED)]:
        ax.text(7, y_b, name, color=TEXT_WHITE, fontsize=7.2, va='center', zorder=4)
        if delta > 0:
            ax.add_patch(patches.Rectangle((32, y_b - 1.2), delta * 45, 2.4, facecolor=GREEN, edgecolor=TEXT_WHITE, linewidth=0.5, zorder=4))
            ax.text(32 + delta * 45 + 1.5, y_b, f"+{delta:.2f}", color=GREEN, fontsize=7.2, weight='bold', va='center', zorder=4)
        else:
            ax.add_patch(patches.Rectangle((32 + delta * 45, y_b - 1.2), abs(delta) * 45, 2.4, facecolor=RED, edgecolor=TEXT_WHITE, linewidth=0.5, zorder=4))
            ax.text(32 + delta * 45 - 6.5, y_b, f"{delta:.2f}", color=RED, fontsize=7.2, weight='bold', va='center', zorder=4)
        y_b -= 4.2
        
    ax.text(7, 12, "Full Institutional Transparency: Users see the mathematical 'why' behind every signal, eliminating black-box opacity.", color=TEXT_MUTED, fontsize=7.2, zorder=3)
    
    out_path = OUT_DIR / "panel_12_shap_explainability.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# PANEL 13: STOCK ANALYSIS & PREDICTION OUTPUT
# ==============================================================================
def gen_panel_13():
    fig, ax = create_base_panel(13, "Multi-Horizon Prediction Output", "Right: Results & Application")
    
    add_box(ax, 5, 48, 43, 36, "Multi-Horizon Forecast Trajectory", "Combined LSTM + ARIMA Ensemble", border=CYAN)
    ax.text(7, 75, "• Current Market Price (Base P_0): 1174.60\n• 1-Day Forecast (T + 1): 1171.00 (-0.31%)\n• 7-Day Forecast (T + 7): 1169.24 (-0.46%)\n• 30-Day Forecast (T + 30): 1159.65 (-1.27%)\n• Forecast Methodology:\n  Weighted combination of LSTM sequential recurrent\n  trajectory and ARIMA autoregressive mean-reversion\n  eliminates wild single-model extrapolations.", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 52, 48, 43, 36, "Final Verdict & Signal Confidence", "Executive Decision Support", border=PURPLE)
    ax.text(54, 75, "• Final Recommendation: HOLD\n• Consensus Probability: P_consensus = 0.4460\n• Decision Delta: Δ = -0.0540 (within [-0.10, +0.10])\n• Model Dispersion: D = 0.0528 (Low Variance)\n• Overall Confidence: C = 0.1023\n• Data Quality Rating: partialEnsemble (4 of 5 Active)\n• Sentiment Polarity: 0.00 (Neutral)\n• Divergence Flag: False (No contradiction)", color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
    
    add_box(ax, 5, 8, 90, 37, "Member Model Signal Breakdown Table", "Constituent Probability Decomposition", border=GREEN)
    
    # Table header
    headers = ["Model Family", "Raw Prob", "Calibrated Prob", "Assigned Weight", "Individual Signal", "Status"]
    col_x = [7, 26, 42, 60, 77, 88]
    for h, x in zip(headers, col_x):
        ax.text(x, 37, h.upper(), color=CYAN, fontsize=7.3, weight='bold', zorder=4)
        
    rows = [
        ("XGBoost", "0.6558", "0.4647", "0.350", "-0.0706", "ACTIVE", GREEN),
        ("Random Forest", "0.5774", "0.4638", "0.300", "-0.0724", "ACTIVE", GREEN),
        ("LSTM Network", "0.4811", "0.4811", "0.200", "-0.0378", "ACTIVE", GREEN),
        ("ARIMA Model", "0.3198", "0.3198", "0.150", "-0.3604", "ACTIVE", GREEN),
        ("FinBERT Sentiment", "N/A", "0.0000", "0.000", "0.0000", "EXCLUDED", TEXT_MUTED)
    ]
    y_r = 31
    for r in rows:
        for i, val in enumerate(r[:5]):
            ax.text(col_x[i], y_r, val, color=TEXT_WHITE, fontsize=7.2, zorder=4)
        ax.text(col_x[5], y_r, r[5], color=r[6], fontsize=7.2, weight='bold', zorder=4)
        y_r -= 4.2
        
    out_path = OUT_DIR / "panel_13_prediction_output.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# PANEL 14: SYSTEM ARCHITECTURE
# ==============================================================================
def gen_panel_14():
    fig, ax = create_base_panel(14, "Multi-Tier Monorepo Clean Architecture", "Center: AI/ML Intelligence")
    
    # 3 Tiers
    tiers = [
        ("Presentation Tier (apps/web)", 5, 62, 90, 22, "#064E3B", GREEN, [
            "• Framework: Next.js 15 (App Router) + React 19 + TypeScript + Tailwind CSS",
            "• Cybernetic HUD UI: Glassmorphism cards, responsive dark layout, glowing metrics",
            "• Charting & Reactive Stream: Lightweight Charts (v5) + Native WebSocket Client"
        ]),
        ("Core API Gateway Tier (apps/core-api)", 5, 36, 90, 22, "#1E3A8A", CYAN, [
            "• Framework: FastAPI + Python 3.11 + Async SQLAlchemy 2 + Pydantic v2",
            "• Database & Cache: PostgreSQL 16 (Relational Auth/Portfolio) + Redis 7 (Broker/Cache)",
            "• Security & Proxy: JWT Authentication, RBAC, Internal AI Proxy (X-Internal-Service-Token)"
        ]),
        ("Predictive AI Tier (apps/ai-service)", 5, 10, 90, 22, "#4C1D95", PURPLE, [
            "• Framework: FastAPI + PyTorch (LSTM) + statsmodels (ARIMA) + scikit-learn (RF)",
            "• Ensemble & XAI: XGBoost + Hugging Face Transformers (FinBERT) + SHAP Explainability",
            "• Persistence: Containerized volume /app/data storing versioned .pt / .joblib artifacts"
        ])
    ]
    
    for title, x, y, w, h, col, bcol, bullets in tiers:
        ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3", facecolor=col, edgecolor=bcol, linewidth=1.5, zorder=2))
        ax.text(x + 2, y + h - 4.5, title.upper(), color=TEXT_WHITE, fontsize=8.5, weight='bold', zorder=3)
        y_b = y + h - 8.5
        for b in bullets:
            ax.text(x + 4, y_b, b, color=TEXT_WHITE, fontsize=7.2, zorder=3)
            y_b -= 4.2
            
    # Connector arrows
    ax.annotate("HTTPS / WSS (Port 3000 -> 8000)", xy=(50, 58), xytext=(50, 62), arrowprops=dict(arrowstyle="<->", lw=1.8, color=CYAN), ha='center', zorder=4)
    ax.annotate("Internal AI Proxy Token (Port 8000 -> 8001)", xy=(50, 32), xytext=(50, 36), arrowprops=dict(arrowstyle="<->", lw=1.8, color=PURPLE), ha='center', zorder=4)
    
    out_path = OUT_DIR / "panel_14_system_architecture.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# PANEL 15: ACTUAL APPLICATION DASHBOARD SHOWCASE
# ==============================================================================
def gen_panel_15():
    fig, ax = create_base_panel(15, "Live Running Application Dashboard Showcase", "Right: Results & Application")
    
    # Embed real screenshot
    if SCREENSHOT_PATH.exists():
        try:
            img = Image.open(SCREENSHOT_PATH)
            # Crop slightly if needed, or display centered
            ax.imshow(img, extent=[5, 95, 28, 84], zorder=3, aspect='auto')
        except Exception as e:
            print("Error loading screenshot:", e)
    else:
        ax.text(50, 56, "[REAL APPLICATION SCREENSHOT: Next.js 15 HUD Dashboard]", color=CYAN, fontsize=12, ha='center', zorder=3)
        
    add_box(ax, 5, 8, 90, 18, "Live Running System Interface (Verified)", "Production-Grade Cybernetic Financial HUD", border=CYAN)
    ax.text(7, 18, "• Dark Cybernetic HUD Theme: Custom CSS design tokens with electric cyan borders and deep navy backdrop.", color=TEXT_WHITE, fontsize=7.4, zorder=4)
    ax.text(7, 13, "• Real-Time WebSocket Streaming: Pushes live market updates and multi-model consensus signals instantly.", color=TEXT_WHITE, fontsize=7.4, zorder=4)
    ax.text(7, 8.5, "• Verified Functionality: Built with Next.js 15, FastAPI, PyTorch, and Lightweight Charts.", color=TEXT_MUTED, fontsize=7.2, zorder=4)
    
    out_path = OUT_DIR / "panel_15_dashboard_showcase.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# PANEL 16: ADVANTAGES & CONCLUSION
# ==============================================================================
def gen_panel_16():
    fig, ax = create_base_panel(16, "Platform Advantages & Project Conclusion", "Right: Results & Application")
    
    add_box(ax, 5, 48, 43, 36, "Key Technical Advantages", "Engineered for Resilience & Speed", border=CYAN)
    advs = [
        "1. Multi-Paradigm Robustness:\n   Ensemble combines deep learning, statistical\n   modeling, and tree algorithms, eliminating single-\n   model blind spots.",
        "2. Explainability First:\n   SHAP feature attributions demystify recommendations\n   for institutional & retail investors alike.",
        "3. Real-Time Reactive Stream:\n   WebSocket architecture pushes updates instantly\n   without manual browser reloads.",
        "4. Risk-Penalized Conviction:\n   Dispersion metric reduces confidence during high\n   inter-model disagreement."
    ]
    y_pos = 76
    for a in advs:
        ax.text(7, y_pos, a, color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
        y_pos -= 9.0
        
    add_box(ax, 52, 48, 43, 36, "Enterprise Readiness", "Clean Microservice Architecture", border=PURPLE)
    ents = [
        "1. Clean Monorepo Boundary:\n   Dockerized microservices maintain strict\n   separation of concerns.",
        "2. Defensive Security Perimeter:\n   Internal AI proxy with shared secret authentication\n   protects computational endpoints.",
        "3. Zero-Data Leakage Design:\n   Chronological data splits & train-only scalers\n   prevent future information leakage.",
        "4. Graceful Degradation:\n   Freshness gates & fallback safety ensure the system\n   never crashes when data is stale."
    ]
    y_pos = 76
    for e in ents:
        ax.text(54, y_pos, e, color=TEXT_WHITE, fontsize=7.2, va='top', zorder=3)
        y_pos -= 9.0
        
    add_box(ax, 5, 8, 90, 37, "Project Conclusion & Academic Significance", "VTU Final Year Engineering Major Project", border=GREEN)
    ax.text(7, 36, "INVEST IQ successfully bridges the divide between theoretical AI modeling and practical investment decision support.", color=GREEN, fontsize=7.8, weight='bold', zorder=3)
    ax.text(7, 28, "By uniting sequential LSTM memory, ARIMA statistical mean-reversion, Random Forest & XGBoost non-linear classification,\nand FinBERT news sentiment under a calibrated consensus Decision Engine with SHAP explainability, the platform proves that\nhybrid multi-paradigm systems deliver superior reliability and interpretability over single black-box models.", color=TEXT_WHITE, fontsize=7.3, va='top', zorder=3)
    ax.text(7, 13, "Developed at Sampoorna Institute of Technology & Research (SITAR) under the Visvesvaraya Technological University (VTU)\n2022 Scheme for the academic year 2026–2027.", color=CYAN, fontsize=7.4, weight='semibold', zorder=3)
    
    out_path = OUT_DIR / "panel_16_advantages_conclusion.png"
    plt.savefig(out_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", out_path)

# ==============================================================================
# MASTER EXHIBITION BOARD ASSEMBLER (Panoramic 7200 x 4200 px)
# ==============================================================================
def generate_master_board():
    print("Assembling Master Exhibition Board...")
    # Dimensions: 7200 x 4200 (12:7 ratio, ideal for 6-ft x 3.5-ft cardboard chart)
    board_w = 7200
    board_h = 4200
    
    # Load all 16 panels
    panel_files = [OUT_DIR / f"panel_{i:02d}_{name}.png" for i, name in [
        (1, "title_logo"), (2, "problem_objectives"), (3, "market_data"),
        (4, "preprocessing"), (5, "technical_indicators"), (6, "lstm_architecture"),
        (7, "arima_forecasting"), (8, "random_forest"), (9, "xgboost_model"),
        (10, "finbert_sentiment"), (11, "decision_engine"), (12, "shap_explainability"),
        (13, "prediction_output"), (14, "system_architecture"), (15, "dashboard_showcase"),
        (16, "advantages_conclusion")
    ]]
    
    panels = {}
    for i, pfile in enumerate(panel_files, start=1):
        if pfile.exists():
            panels[i] = Image.open(pfile)
            
    # Create master image with dark navy gradient background
    master = Image.new("RGB", (board_w, board_h), color="#050814")
    draw = ImageDraw.Draw(master)
    
    # Draw subtle background grid
    grid_spacing = 100
    for gx in range(0, board_w, grid_spacing):
        draw.line([(gx, 0), (gx, board_h)], fill="#0A1128", width=1)
    for gy in range(0, board_h, grid_spacing):
        draw.line([(0, gy), (board_w, gy)], fill="#0A1128", width=1)
        
    # Master Header Bar (top 350 px)
    draw.rectangle([(60, 50), (board_w - 60, 360)], fill="#0A1128", outline="#00F2FE", width=4)
    # Header texts
    try:
        font_large = ImageFont.truetype("arialbd.ttf", 90)
        font_sub = ImageFont.truetype("arial.ttf", 36)
        font_col = ImageFont.truetype("arialbd.ttf", 42)
    except:
        font_large = font_sub = font_col = ImageFont.load_default()
        
    draw.text((board_w / 2, 120), "INVEST IQ: INTELLIGENT STOCK MARKET PREDICTION SYSTEM", fill="#FFFFFF", font=font_large, anchor="mm")
    draw.text((board_w / 2, 220), "HYBRID MACHINE LEARNING & SENTIMENT ANALYSIS FOR INVESTMENT DECISION SUPPORT", fill="#00F2FE", font=font_sub, anchor="mm")
    draw.text((board_w / 2, 290), "VISVESVARAYA TECHNOLOGICAL UNIVERSITY (VTU 2022 SCHEME)  •  SAMPOORNA INSTITUTE OF TECHNOLOGY AND RESEARCH (SITAR)", fill="#94A3B8", font=font_sub, anchor="mm")
    
    # 3 Section Column Headers
    # LEFT: 60 to 2380 (width ~ 2300)
    # CENTER: 2450 to 4750 (width ~ 2300)
    # RIGHT: 4820 to 7140 (width ~ 2300)
    
    col_w = 2300
    col_left_x = 60
    col_center_x = 2450
    col_right_x = 4840
    
    section_y = 390
    sec_h = 70
    
    draw.rectangle([(col_left_x, section_y), (col_left_x + col_w, section_y + sec_h)], fill="#0D1838", outline="#00F2FE", width=3)
    draw.text((col_left_x + col_w / 2, section_y + sec_h / 2), "SECTION 1: INPUT & DATA PROCESSING", fill="#00F2FE", font=font_col, anchor="mm")
    
    draw.rectangle([(col_center_x, section_y), (col_center_x + col_w, section_y + sec_h)], fill="#0D1838", outline="#8B5CF6", width=3)
    draw.text((col_center_x + col_w / 2, section_y + sec_h / 2), "SECTION 2: HYBRID AI/ML INTELLIGENCE", fill="#8B5CF6", font=font_col, anchor="mm")
    
    draw.rectangle([(col_right_x, section_y), (col_right_x + col_w, section_y + sec_h)], fill="#0D1838", outline="#10B981", width=3)
    draw.text((col_right_x + col_w / 2, section_y + sec_h / 2), "SECTION 3: RESULTS & REAL APPLICATION", fill="#10B981", font=font_col, anchor="mm")
    
    # Now place panels in 3 columns
    # Panel sizes inside columns:
    # In each column, we place stacked cards
    
    # LEFT COLUMN (4 panels: Panel 2, 3, 4, 5)
    # y range: 480 to 4080 (available height = 3600)
    # 4 panels: each ~ 860 px height
    p_h_left = 870
    left_panels = [2, 3, 4, 5]
    for idx, p_num in enumerate(left_panels):
        py = 480 + idx * 900
        if p_num in panels:
            p_img = panels[p_num].resize((col_w, p_h_left), Image.Resampling.LANCZOS)
            master.paste(p_img, (col_left_x, py))
            
    # CENTER COLUMN:
    # Panel 1 (Title / Banner) at top: height 780
    # Panel 14 (System Architecture): height 780
    # 5 Models Grid (Panels 6, 7, 8, 9, 10): 2 rows (Panel 6,7,8 top row, 9,10,11 bottom row or 2x3 grid)
    # Let's stack:
    # Panel 1: y = 480, h = 680
    # Panel 14 (Architecture): y = 1180, h = 680
    # 5 Models + Decision Engine (Panels 6, 7, 8, 9, 10, 11) in 2 rows of 3!
    # row 1 (Panels 6, 7, 8): width = 740 each, height = 750, y = 1880
    # row 2 (Panels 9, 10, 11): width = 740 each, height = 750, y = 2650
    # Panel 11 large below: y = 3420, h = 660, full width col_w!
    
    if 1 in panels:
        p1 = panels[1].resize((col_w, 680), Image.Resampling.LANCZOS)
        master.paste(p1, (col_center_x, 480))
        
    if 14 in panels:
        p14 = panels[14].resize((col_w, 680), Image.Resampling.LANCZOS)
        master.paste(p14, (col_center_x, 1180))
        
    # Grid of 5 models + decision engine
    grid_w = 746
    grid_h = 700
    grid_models = [
        (6, col_center_x, 1880),
        (7, col_center_x + grid_w + 30, 1880),
        (8, col_center_x + (grid_w + 30) * 2, 1880),
        (9, col_center_x, 2600),
        (10, col_center_x + grid_w + 30, 2600),
        (11, col_center_x + (grid_w + 30) * 2, 2600)
    ]
    for p_num, gx, gy in grid_models:
        if p_num in panels:
            p_img = panels[p_num].resize((grid_w, grid_h), Image.Resampling.LANCZOS)
            master.paste(p_img, (gx, gy))
            
    # Decision Engine Expanded Panel 11 (full banner) at bottom of center:
    if 11 in panels:
        p11_wide = panels[11].resize((col_w, 750), Image.Resampling.LANCZOS)
        master.paste(p11_wide, (col_center_x, 3320))
        
    # RIGHT COLUMN (4 panels: Panel 12 SHAP, Panel 13 Prediction, Panel 15 Dashboard, Panel 16 Conclusion)
    right_panels = [12, 13, 15, 16]
    for idx, p_num in enumerate(right_panels):
        py = 480 + idx * 900
        if p_num in panels:
            p_img = panels[p_num].resize((col_w, p_h_left), Image.Resampling.LANCZOS)
            master.paste(p_img, (col_right_x, py))
            
    # Draw glowing pipeline connection arrows between sections
    # Arrow 1: Left col to Center col (Data to AI Models)
    arrow_y1 = 1520
    draw.line([(col_left_x + col_w + 10, arrow_y1), (col_center_x - 10, arrow_y1)], fill="#00F2FE", width=8)
    draw.polygon([(col_center_x - 10, arrow_y1), (col_center_x - 30, arrow_y1 - 15), (col_center_x - 30, arrow_y1 + 15)], fill="#00F2FE")
    
    # Arrow 2: Center col to Right col (Decision Engine to Results/Dashboard)
    arrow_y2 = 2950
    draw.line([(col_center_x + col_w + 10, arrow_y2), (col_right_x - 10, arrow_y2)], fill="#10B981", width=8)
    draw.polygon([(col_right_x - 10, arrow_y2), (col_right_x - 30, arrow_y2 - 15), (col_right_x - 30, arrow_y2 + 15)], fill="#10B981")
    
    master_path = OUT_DIR / "invest_iq_master_exhibition_board.png"
    master.save(master_path, quality=95)
    print("Master Board Saved Successfully:", master_path)

# ==============================================================================
# PRINT-READY MULTI-PAGE PDF GENERATOR
# ==============================================================================
def compile_exhibition_pdf():
    print("Compiling print-ready PDF...")
    pdf_path = BASE_DIR / "INVEST_IQ_Exhibition_Chart_Complete.pdf"
    
    # We create landscape A4 document
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=landscape(A4),
        leftMargin=15,
        rightMargin=15,
        topMargin=15,
        bottomMargin=15
    )
    
    story = []
    
    # Page 1: Master Landscape Board
    master_path = OUT_DIR / "invest_iq_master_exhibition_board.png"
    if master_path.exists():
        story.append(RLImage(str(master_path), width=810, height=540))
        story.append(PageBreak())
        
    # Pages 2 - 17: Individual Panels
    panel_files = [OUT_DIR / f"panel_{i:02d}_{name}.png" for i, name in [
        (1, "title_logo"), (2, "problem_objectives"), (3, "market_data"),
        (4, "preprocessing"), (5, "technical_indicators"), (6, "lstm_architecture"),
        (7, "arima_forecasting"), (8, "random_forest"), (9, "xgboost_model"),
        (10, "finbert_sentiment"), (11, "decision_engine"), (12, "shap_explainability"),
        (13, "prediction_output"), (14, "system_architecture"), (15, "dashboard_showcase"),
        (16, "advantages_conclusion")
    ]]
    
    for pfile in panel_files:
        if pfile.exists():
            story.append(RLImage(str(pfile), width=810, height=540))
            story.append(PageBreak())
            
    doc.build(story)
    print("Print-Ready PDF Generated Successfully:", pdf_path)

if __name__ == "__main__":
    print("Executing complete exhibition chart generation pipeline...")
    gen_panel_01()
    gen_panel_02()
    gen_panel_03()
    gen_panel_04()
    gen_panel_05()
    gen_panel_06()
    gen_panel_07()
    gen_panel_08()
    gen_panel_09()
    gen_panel_10()
    gen_panel_11()
    gen_panel_12()
    gen_panel_13()
    gen_panel_14()
    gen_panel_15()
    gen_panel_16()
    generate_master_board()
    compile_exhibition_pdf()
    print("ALL EXHIBITION ASSETS SUCCESSFULLY CREATED!")
