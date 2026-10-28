import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

# ==========================================
# FILE PATHS & ASSETS
# ==========================================
ROOT = r"c:\md_salman\INVEST_IQ"
OUT_PDF = os.path.join(ROOT, "INVEST_IQ_Final_Project_Report.pdf")
OUT_DOCX = os.path.join(ROOT, "INVEST_IQ_Final_Project_Report.docx")

VTU_SEAL = os.path.join(ROOT, "downloads", "extracted_docx", "word", "media", "image1.png")
SITAR_LOGO = os.path.join(ROOT, "downloads", "extracted_docx", "word", "media", "image2.jpeg")

FIG_DIR = os.path.join(ROOT, "scratch", "report_figures")
FIG_1_1 = os.path.join(FIG_DIR, "fig1_1_conceptual_workflow.png")
FIG_4_1 = os.path.join(FIG_DIR, "fig4_1_system_architecture.png")
FIG_7_2 = os.path.join(FIG_DIR, "fig7_2_cumulative_returns.png")
FIG_7_3 = os.path.join(FIG_DIR, "fig7_3_max_drawdown_comparison.png")
FIG_7_4 = os.path.join(FIG_DIR, "fig7_4_shap_waterfall.png")

UI_SWAGGER = os.path.join(ROOT, "scratch", "slide15_swagger.png")
UI_PREDICTION = os.path.join(ROOT, "scratch", "slide15_aapl_prediction.png")
UI_NEXTJS = os.path.join(ROOT, "scratch", "slide15_nextjs_ui.png")
UI_FULL = os.path.join(ROOT, "scratch", "nextjs_screenshot.png")

print("Checking assets...")
for path in [VTU_SEAL, SITAR_LOGO, FIG_1_1, FIG_4_1, FIG_7_2, FIG_7_3, FIG_7_4, UI_SWAGGER, UI_PREDICTION, UI_NEXTJS]:
    if not os.path.exists(path):
        print(f"Warning: Missing asset {path}")

print("Assets verified.")
