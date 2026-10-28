import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas
import PyPDF2

# Add scratch to path for imports
ROOT = r"c:\md_salman\INVEST_IQ"
sys.path.append(os.path.join(ROOT, "scratch"))

from report_data import METADATA, ABBREVIATIONS, REFERENCES
from chapters_p1 import CHAPTER_1, CHAPTER_2, CHAPTER_3
from chapters_p2 import CHAPTER_4, CHAPTER_5, CHAPTER_6
from chapters_p3 import CHAPTER_7, CHAPTER_8, CHAPTER_9, APPENDICES
from report_tables import (
    TABLE_2_1_DATA, TABLE_3_1_DATA, TABLE_3_2_DATA, TABLE_7_1_DATA,
    TABLE_8_1_DATA, TABLE_8_2_DATA, TABLE_C_1_DATA
)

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

ALL_CHAPTERS = [CHAPTER_1, CHAPTER_2, CHAPTER_3, CHAPTER_4, CHAPTER_5, CHAPTER_6, CHAPTER_7, CHAPTER_8, CHAPTER_9]

def escape_xml(s):
    if not isinstance(s, str):
        s = str(s)
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ==========================================
# PART 1: REPORTLAB NUMBERED CANVAS
# ==========================================
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_decorations(self, page_count):
        # Page 1: Outer Cover, Page 2: Inner Title -> No header/footer
        if self._pageNumber <= 2:
            return

        self.saveState()
        self.setFont("Times-Roman", 9)
        self.setStrokeColor(colors.HexColor("#94A3B8"))
        self.setLineWidth(0.5)

        # Preliminary pages (Pages 3 to 9): Lower-case Roman numerals
        if self._pageNumber <= 9:
            self.line(90, 48, 595.27 - 72, 48)
            self.drawString(90, 36, "Sampoorna Institute of Technology and Research (SITAR), Channapatna")
            roman_pages = ["", "", "", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"]
            rom = roman_pages[self._pageNumber] if self._pageNumber < len(roman_pages) else str(self._pageNumber)
            self.drawRightString(595.27 - 72, 36, f"Page {rom}")
        else:
            # Main chapter pages (Page 10 onwards): Arabic numerals (Page 1, 2, ...)
            # Running Header
            self.drawString(90, 841.89 - 36, "INVEST IQ: Stock Market Prediction System | VTU Final Project Report")
            self.drawRightString(595.27 - 72, 841.89 - 36, "Dept. of CSE (AIML)")
            self.line(90, 841.89 - 40, 595.27 - 72, 841.89 - 40)

            # Running Footer
            self.line(90, 48, 595.27 - 72, 48)
            self.drawString(90, 36, "Sampoorna Institute of Technology and Research (SITAR), Channapatna")
            main_p = self._pageNumber - 9
            main_total = page_count - 9
            self.drawRightString(595.27 - 72, 36, f"Page {main_p} of {main_total}")

        self.restoreState()


# ==========================================
# PART 2: REPORTLAB STORY BUILDER
# ==========================================
def build_pdf_story(toc_pages=None, fig_pages=None, tbl_pages=None):
    # Default fallback pages if first pass
    if toc_pages is None:
        toc_pages = {
            "cert": "iii", "decl": "iv", "ack": "v", "abs": "vi", "toc": "vii", "lists": "viii", "abbr": "ix",
            "ch1": "1", "ch2": "7", "ch3": "13", "ch4": "17", "ch5": "20", "ch6": "23",
            "ch7": "26", "ch8": "29", "ch9": "33", "ref": "35",
            "appA": "38", "appB": "39", "appC": "40", "appD": "41"
        }
    if fig_pages is None:
        fig_pages = {"1.1": "3", "4.1": "18", "6.1": "25", "6.2": "25", "8.1": "30", "8.2": "31", "8.3": "32"}
    if tbl_pages is None:
        tbl_pages = {"2.1": "11", "3.1": "15", "3.2": "16", "7.1": "26", "8.1": "30", "8.2": "31", "C.1": "40"}

    # Typography & Styles
    styles = getSampleStyleSheet()

    style_cover_title = ParagraphStyle(
        'CoverTitle', parent=styles['Normal'],
        fontName='Times-Bold', fontSize=15, leading=20, alignment=1, textColor=colors.HexColor("#0F172A")
    )
    style_cover_subtitle = ParagraphStyle(
        'CoverSubTitle', parent=styles['Normal'],
        fontName='Times-Bold', fontSize=11, leading=15, alignment=1, textColor=colors.HexColor("#1E3A8A")
    )
    style_cover_text = ParagraphStyle(
        'CoverText', parent=styles['Normal'],
        fontName='Times-Roman', fontSize=10, leading=14, alignment=1, textColor=colors.HexColor("#1E293B")
    )
    style_chapter_h1 = ParagraphStyle(
        'ChapterH1', parent=styles['Normal'],
        fontName='Times-Bold', fontSize=14, leading=18, alignment=0, textColor=colors.HexColor("#0F172A"),
        spaceBefore=12, spaceAfter=8, keepWithNext=True
    )
    style_section_h2 = ParagraphStyle(
        'SectionH2', parent=styles['Normal'],
        fontName='Times-Bold', fontSize=11.5, leading=15, alignment=0, textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=10, spaceAfter=4, keepWithNext=True
    )
    style_subsection_h3 = ParagraphStyle(
        'SubSectionH3', parent=styles['Normal'],
        fontName='Times-Bold', fontSize=10.5, leading=14, alignment=0, textColor=colors.HexColor("#334155"),
        spaceBefore=6, spaceAfter=3, keepWithNext=True
    )
    style_body = ParagraphStyle(
        'BodyDark', parent=styles['Normal'],
        fontName='Times-Roman', fontSize=9.5, leading=13.5, alignment=4, textColor=colors.HexColor("#0F172A"),
        spaceAfter=5
    )
    style_caption = ParagraphStyle(
        'Caption', parent=styles['Normal'],
        fontName='Times-Italic', fontSize=8.5, leading=11, alignment=1, textColor=colors.HexColor("#334155"),
        spaceBefore=3, spaceAfter=8
    )
    style_tbl_hdr = ParagraphStyle(
        'TblHdr', parent=styles['Normal'],
        fontName='Times-Bold', fontSize=7.5, leading=9.5, alignment=1, textColor=colors.white
    )
    style_tbl_cell = ParagraphStyle(
        'TblCell', parent=styles['Normal'],
        fontName='Times-Roman', fontSize=7.5, leading=9.5, alignment=0, textColor=colors.HexColor("#0F172A")
    )
    style_abbr_cell = ParagraphStyle(
        'AbbrCell', parent=styles['Normal'],
        fontName='Times-Roman', fontSize=7.5, leading=9.5, alignment=0, textColor=colors.HexColor("#0F172A")
    )

    story = []

    # Helper to render styled tables
    def make_rl_table(data, col_widths):
        table_rows = []
        for r_idx, row in enumerate(data):
            row_cells = []
            for c in row:
                if r_idx == 0:
                    row_cells.append(Paragraph(f"<b>{escape_xml(c)}</b>", style_tbl_hdr))
                else:
                    row_cells.append(Paragraph(escape_xml(c), style_tbl_cell))
            table_rows.append(row_cells)

        t = Table(table_rows, colWidths=col_widths, repeatRows=1)
        t_style = [
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E3A8A")),
            ('ALIGN', (0,0), (-1,0), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#CBD5E1")),
            ('TOPPADDING', (0,0), (-1,-1), 2),
            ('BOTTOMPADDING', (0,0), (-1,-1), 2),
            ('LEFTPADDING', (0,0), (-1,-1), 3),
            ('RIGHTPADDING', (0,0), (-1,-1), 3),
        ]
        for r in range(1, len(data)):
            bg = colors.HexColor("#F8FAFC") if r % 2 == 1 else colors.white
            t_style.append(('BACKGROUND', (0, r), (-1, r), bg))
        t.setStyle(TableStyle(t_style))
        return t

    # ----------------------------------------------------
    # PRELIMINARY 1: OUTER COVER PAGE (Page 1)
    # ----------------------------------------------------
    story.append(Paragraph("<b>VISVESVARAYA TECHNOLOGICAL UNIVERSITY</b>", style_cover_title))
    story.append(Paragraph("“Jnana Sangama”, Belagavi – 590018, Karnataka, India", style_cover_text))
    story.append(Spacer(1, 10))

    if os.path.exists(VTU_SEAL):
        story.append(RLImage(VTU_SEAL, width=70, height=70))
        story.append(Spacer(1, 10))

    story.append(Paragraph("A FINAL YEAR PROJECT REPORT ON", style_cover_text))
    story.append(Spacer(1, 6))
    story.append(Paragraph(f"“{METADATA['title']}”", style_cover_title))
    story.append(Spacer(1, 10))

    story.append(Paragraph("<i>Submitted in partial fulfillment of the requirements for the award of the degree of</i>", style_cover_text))
    story.append(Paragraph("<b>BACHELOR OF ENGINEERING</b><br/>IN<br/><b>COMPUTER SCIENCE AND ENGINEERING<br/>(ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING)</b>", style_cover_subtitle))
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>Submitted by:</b>", style_cover_text))
    stud_text = "<br/>".join([f"<b>{s['name']}</b> ({s['usn']})" for s in METADATA["students"]])
    story.append(Paragraph(stud_text, style_cover_text))
    story.append(Spacer(1, 10))

    story.append(Paragraph(f"<b>Under the Guidance of:</b><br/><b>{METADATA['guide_name']}</b><br/>{METADATA['guide_designation']}<br/>Sampoorna Institute of Technology and Research", style_cover_text))
    story.append(Spacer(1, 10))

    if os.path.exists(SITAR_LOGO):
        story.append(RLImage(SITAR_LOGO, width=65, height=65))
        story.append(Spacer(1, 8))

    story.append(Paragraph(f"<b>DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING</b><br/><b>{METADATA['institution'].upper()}</b><br/>{METADATA['institution_location']}<br/><b>ACADEMIC YEAR {METADATA['academic_year']}</b>", style_cover_text))
    story.append(PageBreak())

    # ----------------------------------------------------
    # PRELIMINARY 2: INNER TITLE PAGE (Page 2)
    # ----------------------------------------------------
    story.append(Paragraph("<b>VISVESVARAYA TECHNOLOGICAL UNIVERSITY</b>", style_cover_title))
    story.append(Paragraph("“Jnana Sangama”, Belagavi – 590018", style_cover_text))
    story.append(Spacer(1, 14))
    story.append(Paragraph(f"“{METADATA['title']}”", style_cover_title))
    story.append(Spacer(1, 14))
    story.append(Paragraph("<i>A Project Report submitted in partial fulfillment for the award of degree of</i><br/><b>BACHELOR OF ENGINEERING IN CSE (AIML)</b>", style_cover_subtitle))
    story.append(Spacer(1, 18))
    story.append(Paragraph("<b>Candidates:</b><br/>" + stud_text, style_cover_text))
    story.append(Spacer(1, 18))
    story.append(Paragraph(f"<b>Internal Guide:</b><br/>{METADATA['guide_name']}, {METADATA['guide_designation']}", style_cover_text))
    story.append(Spacer(1, 22))
    story.append(Paragraph(f"<b>{METADATA['institution']}</b><br/>{METADATA['institution_location']}<br/>Academic Year: {METADATA['academic_year']}", style_cover_text))
    story.append(PageBreak())

    # ----------------------------------------------------
    # PRELIMINARY 3: CERTIFICATE (Page 3 / iii)
    # ----------------------------------------------------
    story.append(Paragraph(f"<b>{METADATA['institution'].upper()}</b>", style_cover_subtitle))
    story.append(Paragraph(f"{METADATA['institution_location']}<br/><b>DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING (AIML)</b>", style_cover_text))
    story.append(Spacer(1, 14))
    story.append(Paragraph("<b>CERTIFICATE</b>", style_chapter_h1))
    cert_text = (
        f"Certified that the project work entitled <b>“{METADATA['title']}”</b> is a bonafide work carried out by "
        f"<b>ABHISHEK PATAROT (1SZ23CI001)</b>, <b>MD SALMAN A (1SZ23CI005)</b>, and <b>PRAJWAL A.N (1SZ23CI006)</b>, "
        f"bonafide students of Sampoorna Institute of Technology and Research, in partial fulfillment for the award of the degree of "
        f"<b>Bachelor of Engineering in Computer Science and Engineering (Artificial Intelligence and Machine Learning)</b> of the "
        f"<b>Visvesvaraya Technological University, Belagavi</b> during the academic year <b>{METADATA['academic_year']}</b>. "
        f"It is certified that all corrections and suggestions indicated during Internal Assessment reviews have been incorporated "
        f"in the report deposited in the departmental library. The project report has been approved as it satisfies the academic "
        f"requirements in respect of project work prescribed for the said degree."
    )
    story.append(Paragraph(cert_text, style_body))
    story.append(Spacer(1, 40))

    sig_data = [
        [Paragraph(f"___________________<br/><b>Signature of Guide</b><br/>{METADATA['guide_name']}<br/>{METADATA['guide_designation']}", style_body),
         Paragraph(f"___________________<br/><b>Signature of HOD</b><br/>{METADATA['hod_name']}<br/>{METADATA['hod_designation']}", style_body),
         Paragraph(f"___________________<br/><b>Signature of Principal</b><br/>{METADATA['principal_name']}<br/>{METADATA['principal_designation']}", style_body)]
    ]
    t_sig = Table(sig_data, colWidths=[140, 140, 140])
    t_sig.setStyle(TableStyle([('ALIGN', (0,0), (-1,-1), 'CENTER'), ('VALIGN', (0,0), (-1,-1), 'TOP')]))
    story.append(t_sig)
    story.append(Spacer(1, 30))

    viva_data = [
        [Paragraph("<b>External Viva-Voce Examination:</b>", style_subsection_h3), Paragraph("", style_body)],
        [Paragraph("1. Name of Examiner: _______________________", style_body), Paragraph("Signature with Date: _________________", style_body)],
        [Paragraph("2. Name of Examiner: _______________________", style_body), Paragraph("Signature with Date: _________________", style_body)]
    ]
    t_viva = Table(viva_data, colWidths=[210, 210])
    story.append(t_viva)
    story.append(PageBreak())

    # ----------------------------------------------------
    # PRELIMINARY 4: DECLARATION (Page 4 / iv)
    # ----------------------------------------------------
    story.append(Paragraph("<b>DECLARATION</b>", style_chapter_h1))
    decl_text = (
        f"We, <b>ABHISHEK PATAROT (1SZ23CI001)</b>, <b>MD SALMAN A (1SZ23CI005)</b>, and <b>PRAJWAL A.N (1SZ23CI006)</b>, "
        f"students of final year Bachelor of Engineering in Computer Science and Engineering (Artificial Intelligence and Machine Learning) "
        f"at Sampoorna Institute of Technology and Research, Channapatna, hereby declare that this project report entitled "
        f"<b>“{METADATA['title']}”</b> submitted in partial fulfillment of the degree of Bachelor of Engineering is a record of original work "
        f"carried out independently by us under the supervision of <b>{METADATA['guide_name']}</b>, Assistant Professor, Department of Computer Science and Engineering.<br/><br/>"
        f"The matter embodied in this report has not formed the basis for the award of any other Degree, Diploma, Associateship, Fellowship, "
        f"or any other similar title in this or any other Institution or University. In keeping with ethical standards in reporting scientific "
        f"information, due acknowledgements have been made wherever the findings and publications of other researchers have been cited."
    )
    story.append(Paragraph(decl_text, style_body))
    story.append(Spacer(1, 40))

    story.append(Paragraph("<b>Place:</b> Channapatna<br/><b>Date:</b> ______________", style_body))
    story.append(Spacer(1, 30))

    stud_sig_data = [
        [Paragraph("1. ABHISHEK PATAROT (1SZ23CI001)", style_body), Paragraph("Signature: ______________________", style_body)],
        [Paragraph("2. MD SALMAN A (1SZ23CI005)", style_body), Paragraph("Signature: ______________________", style_body)],
        [Paragraph("3. PRAJWAL A.N (1SZ23CI006)", style_body), Paragraph("Signature: ______________________", style_body)]
    ]
    t_stud = Table(stud_sig_data, colWidths=[220, 200])
    story.append(t_stud)
    story.append(PageBreak())

    # ----------------------------------------------------
    # PRELIMINARY 5: ACKNOWLEDGEMENTS (Page 5 / v)
    # ----------------------------------------------------
    story.append(Paragraph("<b>ACKNOWLEDGEMENTS</b>", style_chapter_h1))
    ack_text = (
        f"The satisfaction and euphoria that accompany the successful completion of an engineering project would be incomplete without expressing "
        f"our deepest gratitude to the people whose constant guidance, supervision, and encouragement made this endeavor possible.<br/><br/>"
        f"First and foremost, we express our profound gratitude to our respected Principal, <b>{METADATA['principal_name']}</b>, "
        f"Sampoorna Institute of Technology and Research, Channapatna, for providing an academically vibrant environment, state-of-the-art "
        f"computational infrastructure, and continuous encouragement throughout our undergraduate tenure.<br/><br/>"
        f"We extend our heartfelt gratitude to <b>{METADATA['hod_name']}</b>, Professor and Head of the Department of Computer Science and "
        f"Engineering (AIML), for his visionary leadership, academic support, and constructive criticism during departmental review committee meetings.<br/><br/>"
        f"We convey our deep sense of gratitude and sincere thanks to our respected Project Guide, <b>{METADATA['guide_name']}</b>, "
        f"Assistant Professor, Dept. of CSE, for her invaluable technical guidance, keen interest, consistent mentoring, and patient review "
        f"throughout the design, implementation, and documentation of this project.<br/><br/>"
        f"We also thank all the teaching and non-teaching faculty members of the Department of Computer Science and Engineering for their direct and "
        f"indirect support, and our parents and family members for their unconditional support and encouragement."
    )
    story.append(Paragraph(ack_text, style_body))
    story.append(Spacer(1, 30))
    story.append(Paragraph("<b>ABHISHEK PATAROT (1SZ23CI001)<br/>MD SALMAN A (1SZ23CI005)<br/>PRAJWAL A.N (1SZ23CI006)</b>", style_cover_text))
    story.append(PageBreak())

    # ----------------------------------------------------
    # PRELIMINARY 6: ABSTRACT (Page 6 / vi)
    # ----------------------------------------------------
    story.append(Paragraph("<b>ABSTRACT (EXECUTIVE SUMMARY - VTU 100-WORD FORMAT)</b>", style_chapter_h1))
    exec_abs = (
        "<b>INVEST IQ</b> is an enterprise-grade stock market decision-support platform engineered for Indian equity markets (NSE/BSE). "
        "Built on Clean Architecture, it integrates a Next.js 15 reactive frontend, FastAPI enterprise core, and dedicated AI microservice. "
        "The system synthesizes a six-model hybrid ensemble comprising PyTorch LSTM, statsmodels ARIMA, Facebook Prophet, Scikit-Learn Random Forest, "
        "XGBoost, and HuggingFace FinBERT sentiment analysis. Predictions are aggregated via a confidence-weighted decision engine accompanied by "
        "SHAP game-theoretic explainability. Incorporating real-time Redis WebSockets, strict role-based access control, and 5-year empirical walk-forward "
        "validation across Nifty 50 assets, INVEST IQ delivers transparent, risk-adjusted quantitative insights for retail investors."
    )
    story.append(Paragraph(exec_abs, style_body))
    story.append(Spacer(1, 16))

    story.append(Paragraph("<b>COMPREHENSIVE TECHNICAL ABSTRACT</b>", style_section_h2))
    comp_abs = (
        "Financial market forecasting represents one of the most complex challenges in quantitative computing due to the non-linear, stochastic, "
        "and volatile dynamics governing asset pricing. Individual retail investors frequently operate at a severe information disadvantage, lacking "
        "access to institutional-grade multi-model analytics, real-time sentiment extraction, and transparent decision-support frameworks. "
        "To resolve these deficiencies, this project presents <b>INVEST IQ</b>, an intelligent, explainable stock market prediction and investment "
        "decision-support platform designed specifically for equities listed on the National Stock Exchange (NSE).<br/><br/>"
        "Engineered as an enterprise monorepo using Clean Architecture principles, the platform decouples into three bounded services: an interactive "
        "user interface built using Next.js 15, React 19, and Tailwind CSS; an enterprise Core API backend engineered with FastAPI, asynchronous SQLAlchemy 2, "
        "PostgreSQL 16, and Redis 7; and a dedicated internal Predictive Intelligence microservice secured via service-to-service cryptographic tokens.<br/><br/>"
        "The core computational contribution of INVEST IQ is a <b>Hybrid Multi-Model Decision Engine</b> that synthesizes six distinct algorithmic models: "
        "(1) a multi-layer PyTorch LSTM network modeling sequential temporal dependencies across 7-day and 30-day forecast horizons; (2) an ARIMA model "
        "capturing linear trends; (3) Facebook Prophet modeling seasonal variations and structural changepoints; (4) a Random Forest classifier computing "
        "directional probabilities; (5) an XGBoost classifier; and (6) a pre-trained domain-specific transformer, FinBERT, extracting sentiment polarity. "
        "Model opacity is mitigated by integrating Shapley Additive Explanations (SHAP) through a dedicated TreeExplainer service computing exact feature "
        "attributions across ten technical indicators.<br/><br/>"
        "The platform incorporates an asynchronous Real-Time WebSocket streaming gateway backed by Redis Pub/Sub, delivering live price ticks, portfolio "
        "double-entry calculations, and instant alert notifications. Software quality is verified by an exhaustive suite of <b>962 automated tests</b>. "
        "Rigorous empirical validation was conducted on 5 years of historical market data (1,240 bars per asset, 2021–2026) across five premier Nifty 50 "
        "benchmark assets under expanding walk-forward splits and realistic transaction costs (10 bps and 20 bps), demonstrating robust drawdown mitigation "
        "and risk-adjusted returns."
    )
    story.append(Paragraph(comp_abs, style_body))
    story.append(PageBreak())

    # ----------------------------------------------------
    # PRELIMINARY 7: TABLE OF CONTENTS (Page 7 / vii)
    # ----------------------------------------------------
    story.append(Paragraph("<b>TABLE OF CONTENTS</b>", style_chapter_h1))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1E3A8A"), spaceBefore=2, spaceAfter=8))

    toc_data = [
        [Paragraph("<b>Title / Component</b>", style_subsection_h3), Paragraph("<b>Page</b>", style_subsection_h3)],
        [Paragraph("Certificate of Originality from Institution", style_body), Paragraph(str(toc_pages["cert"]), style_body)],
        [Paragraph("Declaration by the Candidates", style_body), Paragraph(str(toc_pages["decl"]), style_body)],
        [Paragraph("Acknowledgements", style_body), Paragraph(str(toc_pages["ack"]), style_body)],
        [Paragraph("Abstract (Executive & Comprehensive)", style_body), Paragraph(str(toc_pages["abs"]), style_body)],
        [Paragraph("List of Figures & List of Tables", style_body), Paragraph(str(toc_pages["lists"]), style_body)],
        [Paragraph("List of Abbreviations and Acronyms", style_body), Paragraph(str(toc_pages["abbr"]), style_body)],
        [Paragraph("<b>Chapter 1 — Introduction</b>", style_subsection_h3), Paragraph(str(toc_pages["ch1"]), style_body)],
        [Paragraph("<b>Chapter 2 — Literature Survey</b>", style_subsection_h3), Paragraph(str(toc_pages["ch2"]), style_body)],
        [Paragraph("<b>Chapter 3 — System Requirements and Specification</b>", style_subsection_h3), Paragraph(str(toc_pages["ch3"]), style_body)],
        [Paragraph("<b>Chapter 4 — System Analysis and Design</b>", style_subsection_h3), Paragraph(str(toc_pages["ch4"]), style_body)],
        [Paragraph("<b>Chapter 5 — Methodology and Machine Learning Design</b>", style_subsection_h3), Paragraph(str(toc_pages["ch5"]), style_body)],
        [Paragraph("<b>Chapter 6 — Implementation</b>", style_subsection_h3), Paragraph(str(toc_pages["ch6"]), style_body)],
        [Paragraph("<b>Chapter 7 — Testing and Validation</b>", style_subsection_h3), Paragraph(str(toc_pages["ch7"]), style_body)],
        [Paragraph("<b>Chapter 8 — Experimental Results and Performance Analysis</b>", style_subsection_h3), Paragraph(str(toc_pages["ch8"]), style_body)],
        [Paragraph("<b>Chapter 9 — Conclusion and Future Scope</b>", style_subsection_h3), Paragraph(str(toc_pages["ch9"]), style_body)],
        [Paragraph("<b>References (IEEE Standards)</b>", style_subsection_h3), Paragraph(str(toc_pages["ref"]), style_body)],
        [Paragraph("Appendix A: Software Project Execution Manual", style_body), Paragraph(str(toc_pages["appA"]), style_body)],
        [Paragraph("Appendix B: Core API & AI Service OpenAPI Specification", style_body), Paragraph(str(toc_pages["appB"]), style_body)],
        [Paragraph("Appendix C: Model Hyperparameters and Configurations", style_body), Paragraph(str(toc_pages["appC"]), style_body)],
        [Paragraph("Appendix D: Project Review Committee (PRC) Logbook", style_body), Paragraph(str(toc_pages["appD"]), style_body)],
    ]
    t_toc = Table(toc_data, colWidths=[360, 60])
    t_toc.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,0), 1, colors.HexColor("#0F172A")),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('TOPPADDING', (0,0), (-1,-1), 2)
    ]))
    story.append(t_toc)
    story.append(PageBreak())

    # ----------------------------------------------------
    # PRELIMINARY 8: LIST OF FIGURES & LIST OF TABLES (Page 8 / viii)
    # ----------------------------------------------------
    story.append(Paragraph("<b>LIST OF FIGURES</b>", style_chapter_h1))
    story.append(HRFlowable(width="100%", thickness=1.0, color=colors.HexColor("#1E3A8A"), spaceBefore=2, spaceAfter=6))
    fig_data = [
        [Paragraph("<b>Figure Number & Caption</b>", style_subsection_h3), Paragraph("<b>Page</b>", style_subsection_h3)],
        [Paragraph("Figure 1.1: Conceptual Workflow of the INVEST IQ Platform", style_body), Paragraph(str(fig_pages["1.1"]), style_body)],
        [Paragraph("Figure 4.1: Multi-Tier Monorepo Clean Architecture of INVEST IQ", style_body), Paragraph(str(fig_pages["4.1"]), style_body)],
        [Paragraph("Figure 6.1: Actual Application Screen - Next.js 15 AI Predictive Dashboard", style_body), Paragraph(str(fig_pages["6.1"]), style_body)],
        [Paragraph("Figure 6.2: Actual Application Screen - Core API OpenAPI Interactive Documentation", style_body), Paragraph(str(fig_pages["6.2"]), style_body)],
        [Paragraph("Figure 8.1: Out-of-Sample Cumulative Returns Comparison (ICICIBANK.NS)", style_body), Paragraph(str(fig_pages["8.1"]), style_body)],
        [Paragraph("Figure 8.2: Maximum Drawdown Mitigation across Target Benchmark Assets", style_body), Paragraph(str(fig_pages["8.2"]), style_body)],
        [Paragraph("Figure 8.3: Global SHAP Feature Importance Waterfall Plot (TreeExplainer)", style_body), Paragraph(str(fig_pages["8.3"]), style_body)],
    ]
    t_fig = Table(fig_data, colWidths=[360, 60])
    t_fig.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,0), 0.8, colors.HexColor("#0F172A")),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('TOPPADDING', (0,0), (-1,-1), 2)
    ]))
    story.append(t_fig)
    story.append(Spacer(1, 14))

    story.append(Paragraph("<b>LIST OF TABLES</b>", style_chapter_h1))
    story.append(HRFlowable(width="100%", thickness=1.0, color=colors.HexColor("#1E3A8A"), spaceBefore=2, spaceAfter=6))
    tbl_data = [
        [Paragraph("<b>Table Number & Description</b>", style_subsection_h3), Paragraph("<b>Page</b>", style_subsection_h3)],
        [Paragraph("Table 2.1: Systematic Comparative Analysis of Financial Forecasting Literature", style_body), Paragraph(str(tbl_pages["2.1"]), style_body)],
        [Paragraph("Table 3.1: Minimum and Recommended Hardware Specifications", style_body), Paragraph(str(tbl_pages["3.1"]), style_body)],
        [Paragraph("Table 3.2: Production Software and Technology Stack Specifications", style_body), Paragraph(str(tbl_pages["3.2"]), style_body)],
        [Paragraph("Table 7.1: Comprehensive Automated Test Suite Execution Summary", style_body), Paragraph(str(tbl_pages["7.1"]), style_body)],
        [Paragraph("Table 8.1: Multi-Asset Performance Summary (5-Year Historical Walk-Forward Backtest)", style_body), Paragraph(str(tbl_pages["8.1"]), style_body)],
        [Paragraph("Table 8.2: Directional Accuracy and Trading Metrics Under Realistic Transaction Costs", style_body), Paragraph(str(tbl_pages["8.2"]), style_body)],
        [Paragraph("Table C.1: Production Machine Learning Hyperparameter Configurations", style_body), Paragraph(str(tbl_pages["C.1"]), style_body)],
    ]
    t_tbl = Table(tbl_data, colWidths=[360, 60])
    t_tbl.setStyle(TableStyle([
        ('LINEBELOW', (0,0), (-1,0), 0.8, colors.HexColor("#0F172A")),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('TOPPADDING', (0,0), (-1,-1), 2)
    ]))
    story.append(t_tbl)
    story.append(PageBreak())

    # ----------------------------------------------------
    # PRELIMINARY 9: LIST OF ABBREVIATIONS (Page 9 / ix)
    # ----------------------------------------------------
    story.append(Paragraph("<b>LIST OF ABBREVIATIONS AND ACRONYMS</b>", style_chapter_h1))
    story.append(HRFlowable(width="100%", thickness=1.0, color=colors.HexColor("#1E3A8A"), spaceBefore=2, spaceAfter=6))

    abbr_data = []
    # 45 abbreviations in 2 columns (23 rows)
    half = (len(ABBREVIATIONS) + 1) // 2
    for i in range(half):
        row = []
        # Left column
        row.append(Paragraph(f"<b>{ABBREVIATIONS[i][0]}</b>: {ABBREVIATIONS[i][1]}", style_abbr_cell))
        # Right column
        r_idx = i + half
        if r_idx < len(ABBREVIATIONS):
            row.append(Paragraph(f"<b>{ABBREVIATIONS[r_idx][0]}</b>: {ABBREVIATIONS[r_idx][1]}", style_abbr_cell))
        else:
            row.append(Paragraph("", style_abbr_cell))
        abbr_data.append(row)

    t_abbr = Table(abbr_data, colWidths=[210, 210])
    t_abbr.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 1.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1.5),
        ('LEFTPADDING', (0,0), (-1,-1), 2),
        ('RIGHTPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(t_abbr)
    story.append(PageBreak())

    # ----------------------------------------------------
    # CHAPTERS 1 TO 9 (Starts on physical page 10 = Main Page 1)
    # ----------------------------------------------------
    for ch_idx, ch in enumerate(ALL_CHAPTERS):
        story.append(Paragraph(f"<b>{escape_xml(ch['title'])}</b>", style_chapter_h1))
        story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1E3A8A"), spaceBefore=2, spaceAfter=12))

        for sec_title, paragraphs in ch["sections"]:
            story.append(Paragraph(f"<b>{escape_xml(sec_title)}</b>", style_section_h2))
            for p in paragraphs:
                story.append(Paragraph(escape_xml(p), style_body))

            # Embedded Figures and Tables
            # Chapter 1 Figure 1.1
            if sec_title.startswith("1.4") and os.path.exists(FIG_1_1):
                story.append(Spacer(1, 4))
                story.append(RLImage(FIG_1_1, width=420, height=210))
                story.append(Paragraph("Figure 1.1: Conceptual Workflow of the INVEST IQ Platform", style_caption))

            # Chapter 2 Table 2.1
            elif sec_title.startswith("2.5"):
                story.append(Spacer(1, 4))
                story.append(Paragraph("<b>Table 2.1: Systematic Comparative Analysis of Financial Forecasting and Sentiment Literature</b>", style_subsection_h3))
                story.append(make_rl_table(TABLE_2_1_DATA, [75, 75, 75, 108, 100]))
                story.append(Spacer(1, 6))

            # Chapter 3 Table 3.1 & 3.2
            elif sec_title.startswith("3.4"):
                story.append(Spacer(1, 4))
                story.append(Paragraph("<b>Table 3.1: Minimum and Recommended Hardware Specifications</b>", style_subsection_h3))
                story.append(make_rl_table(TABLE_3_1_DATA, [85, 115, 115, 118]))
                story.append(Spacer(1, 6))

            elif sec_title.startswith("3.5"):
                story.append(Spacer(1, 4))
                story.append(Paragraph("<b>Table 3.2: Production Software and Technology Stack Specifications</b>", style_subsection_h3))
                story.append(make_rl_table(TABLE_3_2_DATA, [90, 95, 60, 188]))
                story.append(Spacer(1, 6))

            # Chapter 4 Figure 4.1
            elif sec_title.startswith("4.1") and os.path.exists(FIG_4_1):
                story.append(Spacer(1, 4))
                story.append(RLImage(FIG_4_1, width=420, height=252))
                story.append(Paragraph("Figure 4.1: Multi-Tier Monorepo Clean Architecture of INVEST IQ", style_caption))

            # Chapter 6 Figures 6.1 & 6.2
            elif sec_title.startswith("6.7"):
                if os.path.exists(UI_NEXTJS):
                    story.append(Spacer(1, 4))
                    story.append(RLImage(UI_NEXTJS, width=400, height=225))
                    story.append(Paragraph("Figure 6.1: Actual Application Screen - Next.js 15 AI Predictive Analytics Dashboard", style_caption))
                if os.path.exists(UI_SWAGGER):
                    story.append(Spacer(1, 4))
                    story.append(RLImage(UI_SWAGGER, width=400, height=200))
                    story.append(Paragraph("Figure 6.2: Actual Application Screen - Core API Interactive OpenAPI Documentation", style_caption))

            # Chapter 7 Table 7.1
            elif sec_title.startswith("7.1"):
                story.append(Spacer(1, 4))
                story.append(Paragraph("<b>Table 7.1: Comprehensive Automated Test Suite Execution Summary</b>", style_subsection_h3))
                story.append(make_rl_table(TABLE_7_1_DATA, [70, 75, 45, 45, 58, 140]))
                story.append(Spacer(1, 6))

            # Chapter 8 Figures & Tables
            elif sec_title.startswith("8.3"):
                story.append(Spacer(1, 4))
                story.append(Paragraph("<b>Table 8.1: Multi-Asset Performance Summary (5-Year Historical Walk-Forward Backtest)</b>", style_subsection_h3))
                story.append(make_rl_table(TABLE_8_1_DATA, [60, 65, 42, 45, 52, 52, 52, 65]))
                story.append(Spacer(1, 6))
                if os.path.exists(FIG_7_2):
                    story.append(Spacer(1, 4))
                    story.append(RLImage(FIG_7_2, width=420, height=210))
                    story.append(Paragraph("Figure 8.1: Out-of-Sample Cumulative Returns Comparison (ICICIBANK.NS)", style_caption))

            elif sec_title.startswith("8.4"):
                story.append(Spacer(1, 4))
                story.append(Paragraph("<b>Table 8.2: Directional Accuracy and Trading Metrics Under Realistic Transaction Costs</b>", style_subsection_h3))
                story.append(make_rl_table(TABLE_8_2_DATA, [90, 55, 55, 55, 55, 58, 65]))
                story.append(Spacer(1, 6))
                if os.path.exists(FIG_7_3):
                    story.append(Spacer(1, 4))
                    story.append(RLImage(FIG_7_3, width=400, height=200))
                    story.append(Paragraph("Figure 8.2: Maximum Drawdown Mitigation across Target Benchmark Assets", style_caption))

            elif sec_title.startswith("8.6") and os.path.exists(FIG_7_4):
                story.append(Spacer(1, 4))
                story.append(RLImage(FIG_7_4, width=400, height=200))
                story.append(Paragraph("Figure 8.3: Global SHAP Feature Importance Waterfall Plot (TreeExplainer)", style_caption))

        story.append(PageBreak())

    # ----------------------------------------------------
    # REFERENCES
    # ----------------------------------------------------
    story.append(Paragraph("<b>REFERENCES (IEEE STANDARDS)</b>", style_chapter_h1))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1E3A8A"), spaceBefore=2, spaceAfter=12))
    for r in REFERENCES:
        story.append(Paragraph(escape_xml(r), style_body))
        story.append(Spacer(1, 2))
    story.append(PageBreak())

    # ----------------------------------------------------
    # APPENDICES
    # ----------------------------------------------------
    for app_idx, (app_title, app_paragraphs) in enumerate(APPENDICES):
        story.append(Paragraph(f"<b>{escape_xml(app_title)}</b>", style_chapter_h1))
        story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#1E3A8A"), spaceBefore=2, spaceAfter=12))
        for p in app_paragraphs:
            story.append(Paragraph(escape_xml(p), style_body))
            story.append(Spacer(1, 2))

        # Appendix C Table C.1
        if "APPENDIX C" in app_title:
            story.append(Spacer(1, 4))
            story.append(Paragraph("<b>Table C.1: Production Machine Learning Hyperparameter Configurations</b>", style_subsection_h3))
            story.append(make_rl_table(TABLE_C_1_DATA, [75, 80, 158, 120]))
            story.append(Spacer(1, 6))

        story.append(PageBreak())

    return story


# ==========================================
# PART 3: SCAN PDF TO MAP EXACT PAGES
# ==========================================
def scan_pdf_page_numbers(pdf_path):
    print("Scanning generated PDF for exact physical page positions...")
    reader = PyPDF2.PdfReader(pdf_path)

    toc_targets = {
        "ch1": "CHAPTER 1: INTRODUCTION",
        "ch2": "CHAPTER 2: LITERATURE SURVEY",
        "ch3": "CHAPTER 3: SYSTEM REQUIREMENTS",
        "ch4": "CHAPTER 4: SYSTEM ANALYSIS",
        "ch5": "CHAPTER 5: METHODOLOGY",
        "ch6": "CHAPTER 6: IMPLEMENTATION",
        "ch7": "CHAPTER 7: TESTING AND VALIDATION",
        "ch8": "CHAPTER 8: EXPERIMENTAL RESULTS",
        "ch9": "CHAPTER 9: CONCLUSION AND FUTURE SCOPE",
        "ref": "REFERENCES (IEEE STANDARDS)",
        "appA": "APPENDIX A: SOFTWARE PROJECT",
        "appB": "APPENDIX B: CORE API",
        "appC": "APPENDIX C: MODEL HYPERPARAMETERS",
        "appD": "APPENDIX D: PROJECT REVIEW COMMITTEE"
    }

    fig_targets = {
        "1.1": "Figure 1.1: Conceptual Workflow",
        "4.1": "Figure 4.1: Multi-Tier Monorepo",
        "6.1": "Figure 6.1: Actual Application Screen - Next.js",
        "6.2": "Figure 6.2: Actual Application Screen - Core API",
        "8.1": "Figure 8.1: Out-of-Sample Cumulative Returns",
        "8.2": "Figure 8.2: Maximum Drawdown Mitigation",
        "8.3": "Figure 8.3: Global SHAP Feature Importance"
    }

    tbl_targets = {
        "2.1": "Table 2.1: Systematic Comparative Analysis",
        "3.1": "Table 3.1: Minimum and Recommended Hardware",
        "3.2": "Table 3.2: Production Software and Technology",
        "7.1": "Table 7.1: Comprehensive Automated Test Suite",
        "8.1": "Table 8.1: Multi-Asset Performance Summary",
        "8.2": "Table 8.2: Directional Accuracy and Trading Metrics",
        "C.1": "Table C.1: Production Machine Learning Hyperparameter"
    }

    toc_pages = {
        "cert": "iii", "decl": "iv", "ack": "v", "abs": "vi", "toc": "vii", "lists": "viii", "abbr": "ix"
    }
    fig_pages = {}
    tbl_pages = {}

    # Preliminary pages are pages 1 to 9 (indices 0 to 8).
    # Chapters, figures, and tables in the body of the report start from index 9 (physical page 10 = Main Page 1).
    for idx in range(9, len(reader.pages)):
        txt = reader.pages[idx].extract_text()
        phys_p = idx + 1
        main_p = phys_p - 9

        for k, query in toc_targets.items():
            if k not in toc_pages and query in txt:
                toc_pages[k] = str(main_p)

        for k, query in fig_targets.items():
            if k not in fig_pages and query in txt:
                fig_pages[k] = str(main_p)

        for k, query in tbl_targets.items():
            if k not in tbl_pages and query in txt:
                tbl_pages[k] = str(main_p)

    print("Found TOC pages:", toc_pages)
    print("Found Figure pages:", fig_pages)
    print("Found Table pages:", tbl_pages)

    return toc_pages, fig_pages, tbl_pages


# ==========================================
# PART 4: BUILD COMPLETE DOCX REPORT
# ==========================================
def build_docx_report(toc_pages, fig_pages, tbl_pages):
    print("Building editable DOCX report:", OUT_DOCX)
    doc = docx.Document()

    # Page Margins (VTU Scheme 2022: Left 1.25", Right 1.0", Top 0.75", Bottom 0.75")
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(1.25)
        section.right_margin = Inches(1.0)
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)

    def add_p(text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, bold=False, italic=False, size=11, space_after=6):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.3
        run = p.add_run(text)
        run.bold = bold
        run.italic = italic
        run.font.name = 'Times New Roman'
        run.font.size = Pt(size)
        return p

    def add_heading_1(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(10)
        run = p.add_run(text)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(16)
        run.font.color.rgb = RGBColor(15, 23, 42)
        return p

    def add_heading_2(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        run = p.add_run(text)
        run.bold = True
        run.font.name = 'Times New Roman'
        run.font.size = Pt(13)
        run.font.color.rgb = RGBColor(30, 58, 138)
        return p

    def add_docx_table(data):
        table = doc.add_table(rows=len(data), cols=len(data[0]))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        for r_idx, row in enumerate(data):
            for c_idx, val in enumerate(row):
                cell = table.cell(r_idx, c_idx)
                cell.text = str(val)
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.line_spacing = 1.0
                run = p.runs[0]
                run.font.name = 'Times New Roman'
                run.font.size = Pt(8.5)
                if r_idx == 0:
                    run.bold = True
                    run.font.color.rgb = RGBColor(255, 255, 255)
                    shd = parse_xml(r'<w:shd {} w:fill="1E3A8A"/>'.format(nsdecls('w')))
                    cell._tc.get_or_add_tcPr().append(shd)
                else:
                    if r_idx % 2 == 1:
                        shd = parse_xml(r'<w:shd {} w:fill="F8FAFC"/>'.format(nsdecls('w')))
                        cell._tc.get_or_add_tcPr().append(shd)
        doc.add_paragraph()

    # --- Cover Page ---
    add_p("VISVESVARAYA TECHNOLOGICAL UNIVERSITY", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14)
    add_p("“Jnana Sangama”, Belagavi – 590018, Karnataka, India", align=WD_ALIGN_PARAGRAPH.CENTER, size=10)
    if os.path.exists(VTU_SEAL):
        doc.add_paragraph().alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.paragraphs[-1].add_run().add_picture(VTU_SEAL, width=Inches(1.2))

    add_p("A FINAL YEAR PROJECT REPORT ON", align=WD_ALIGN_PARAGRAPH.CENTER, size=11)
    add_p(f"“{METADATA['title']}”", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=14)
    add_p("Submitted in partial fulfillment of the requirements for the award of degree of\nBACHELOR OF ENGINEERING IN CSE (AIML)", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=11)

    add_p("Submitted by:", align=WD_ALIGN_PARAGRAPH.CENTER, size=10)
    for s in METADATA["students"]:
        add_p(f"{s['name']} ({s['usn']})", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=10)

    add_p(f"Under the Guidance of:\n{METADATA['guide_name']}\n{METADATA['guide_designation']}", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=10)
    if os.path.exists(SITAR_LOGO):
        doc.add_paragraph().alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.paragraphs[-1].add_run().add_picture(SITAR_LOGO, width=Inches(1.0))

    add_p(f"DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING\n{METADATA['institution'].upper()}\n{METADATA['institution_location']}\nACADEMIC YEAR {METADATA['academic_year']}", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=10)
    doc.add_page_break()

    # --- Certificate ---
    add_heading_1("CERTIFICATE")
    add_p(f"Certified that the project work entitled “{METADATA['title']}” is a bonafide work carried out by ABHISHEK PATAROT (1SZ23CI001), MD SALMAN A (1SZ23CI005), and PRAJWAL A.N (1SZ23CI006), bonafide students of Sampoorna Institute of Technology and Research, in partial fulfillment for the award of the degree of Bachelor of Engineering in Computer Science and Engineering (Artificial Intelligence and Machine Learning) of the Visvesvaraya Technological University, Belagavi during the year {METADATA['academic_year']}.")
    doc.add_paragraph()
    add_p(f"Signature of Guide: {METADATA['guide_name']}                Signature of HOD: {METADATA['hod_name']}                Signature of Principal: {METADATA['principal_name']}", bold=True, size=9)
    doc.add_page_break()

    # --- Declaration ---
    add_heading_1("DECLARATION")
    add_p(f"We, ABHISHEK PATAROT (1SZ23CI001), MD SALMAN A (1SZ23CI005), and PRAJWAL A.N (1SZ23CI006), students of Bachelor of Engineering in Computer Science and Engineering (AIML) at Sampoorna Institute of Technology and Research, hereby declare that this project report entitled “{METADATA['title']}” is an authentic record of independent work carried out by us under the guidance of {METADATA['guide_name']}.")
    doc.add_paragraph()
    add_p("1. ABHISHEK PATAROT (1SZ23CI001)\n2. MD SALMAN A (1SZ23CI005)\n3. PRAJWAL A.N (1SZ23CI006)", bold=True)
    doc.add_page_break()

    # --- Acknowledgements ---
    add_heading_1("ACKNOWLEDGEMENTS")
    add_p("We express our heartfelt gratitude to our Principal Dr. H V Byregowda, our HOD Dr. Srinivas Halvi, our Guide Mrs. Bhavya B P, and the faculty members of SITAR for their encouragement and guidance throughout this project.")
    doc.add_page_break()

    # --- Abstract ---
    add_heading_1("ABSTRACT")
    add_p("INVEST IQ is an enterprise-grade stock market decision-support platform engineered for Indian equity markets (NSE/BSE). Built on Clean Architecture, it integrates a Next.js 15 reactive frontend, FastAPI enterprise core, and dedicated AI microservice. The system synthesizes a six-model hybrid ensemble comprising PyTorch LSTM, statsmodels ARIMA, Facebook Prophet, Scikit-Learn Random Forest, XGBoost, and HuggingFace FinBERT sentiment analysis. Predictions are aggregated via a confidence-weighted decision engine accompanied by SHAP game-theoretic explainability. Incorporating real-time Redis WebSockets, strict role-based access control, and 5-year empirical walk-forward validation across Nifty 50 assets, INVEST IQ delivers transparent, risk-adjusted quantitative insights for retail investors.")
    doc.add_page_break()

    # --- Table of Contents ---
    add_heading_1("TABLE OF CONTENTS")
    toc_docx_data = [
        ["Title / Component", "Page"],
        ["Certificate of Originality from Institution", toc_pages["cert"]],
        ["Declaration by the Candidates", toc_pages["decl"]],
        ["Acknowledgements", toc_pages["ack"]],
        ["Abstract (Executive & Comprehensive)", toc_pages["abs"]],
        ["List of Figures & List of Tables", toc_pages["lists"]],
        ["List of Abbreviations and Acronyms", toc_pages["abbr"]],
        ["Chapter 1 — Introduction", toc_pages["ch1"]],
        ["Chapter 2 — Literature Survey", toc_pages["ch2"]],
        ["Chapter 3 — System Requirements and Specification", toc_pages["ch3"]],
        ["Chapter 4 — System Analysis and Design", toc_pages["ch4"]],
        ["Chapter 5 — Methodology and Machine Learning Design", toc_pages["ch5"]],
        ["Chapter 6 — Implementation", toc_pages["ch6"]],
        ["Chapter 7 — Testing and Validation", toc_pages["ch7"]],
        ["Chapter 8 — Experimental Results and Performance Analysis", toc_pages["ch8"]],
        ["Chapter 9 — Conclusion and Future Scope", toc_pages["ch9"]],
        ["References (IEEE Standards)", toc_pages["ref"]],
        ["Appendix A: Software Project Execution Manual", toc_pages["appA"]],
        ["Appendix B: Core API & AI Service OpenAPI Specification", toc_pages["appB"]],
        ["Appendix C: Model Hyperparameters and Configurations", toc_pages["appC"]],
        ["Appendix D: Project Review Committee (PRC) Logbook", toc_pages["appD"]],
    ]
    add_docx_table(toc_docx_data)
    doc.add_page_break()

    # --- List of Figures & Tables ---
    add_heading_1("LIST OF FIGURES")
    fig_docx_data = [
        ["Figure Number & Caption", "Page"],
        ["Figure 1.1: Conceptual Workflow of the INVEST IQ Platform", fig_pages["1.1"]],
        ["Figure 4.1: Multi-Tier Monorepo Clean Architecture of INVEST IQ", fig_pages["4.1"]],
        ["Figure 6.1: Actual Application Screen - Next.js 15 AI Predictive Dashboard", fig_pages["6.1"]],
        ["Figure 6.2: Actual Application Screen - Core API OpenAPI Interactive Documentation", fig_pages["6.2"]],
        ["Figure 8.1: Out-of-Sample Cumulative Returns Comparison (ICICIBANK.NS)", fig_pages["8.1"]],
        ["Figure 8.2: Maximum Drawdown Mitigation across Target Benchmark Assets", fig_pages["8.2"]],
        ["Figure 8.3: Global SHAP Feature Importance Waterfall Plot (TreeExplainer)", fig_pages["8.3"]],
    ]
    add_docx_table(fig_docx_data)

    add_heading_1("LIST OF TABLES")
    tbl_docx_data = [
        ["Table Number & Description", "Page"],
        ["Table 2.1: Systematic Comparative Analysis of Financial Forecasting Literature", tbl_pages["2.1"]],
        ["Table 3.1: Minimum and Recommended Hardware Specifications", tbl_pages["3.1"]],
        ["Table 3.2: Production Software and Technology Stack Specifications", tbl_pages["3.2"]],
        ["Table 7.1: Comprehensive Automated Test Suite Execution Summary", tbl_pages["7.1"]],
        ["Table 8.1: Multi-Asset Performance Summary (5-Year Historical Walk-Forward Backtest)", tbl_pages["8.1"]],
        ["Table 8.2: Directional Accuracy and Trading Metrics Under Realistic Transaction Costs", tbl_pages["8.2"]],
        ["Table C.1: Production Machine Learning Hyperparameter Configurations", tbl_pages["C.1"]],
    ]
    add_docx_table(tbl_docx_data)
    doc.add_page_break()

    # --- List of Abbreviations ---
    add_heading_1("LIST OF ABBREVIATIONS")
    abbr_docx_data = [["Acronym", "Full Expansion"]] + list(ABBREVIATIONS)
    add_docx_table(abbr_docx_data)
    doc.add_page_break()

    # --- Chapters 1 through 9 ---
    for ch in ALL_CHAPTERS:
        add_heading_1(ch["title"])
        for sec_title, paragraphs in ch["sections"]:
            add_heading_2(sec_title)
            for p in paragraphs:
                add_p(p)

            # Insert Figures and Tables
            if sec_title.startswith("1.4") and os.path.exists(FIG_1_1):
                p_img = doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.add_run().add_picture(FIG_1_1, width=Inches(5.5))
                add_p("Figure 1.1: Conceptual Workflow of the INVEST IQ Platform", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=9)

            elif sec_title.startswith("2.5"):
                add_p("Table 2.1: Systematic Comparative Analysis of Financial Forecasting and Sentiment Literature", bold=True, size=9.5)
                add_docx_table(TABLE_2_1_DATA)

            elif sec_title.startswith("3.4"):
                add_p("Table 3.1: Minimum and Recommended Hardware Specifications", bold=True, size=9.5)
                add_docx_table(TABLE_3_1_DATA)

            elif sec_title.startswith("3.5"):
                add_p("Table 3.2: Production Software and Technology Stack Specifications", bold=True, size=9.5)
                add_docx_table(TABLE_3_2_DATA)

            elif sec_title.startswith("4.1") and os.path.exists(FIG_4_1):
                p_img = doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.add_run().add_picture(FIG_4_1, width=Inches(5.5))
                add_p("Figure 4.1: Multi-Tier Monorepo Clean Architecture of INVEST IQ", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=9)

            elif sec_title.startswith("6.7"):
                if os.path.exists(UI_NEXTJS):
                    p_img = doc.add_paragraph()
                    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p_img.add_run().add_picture(UI_NEXTJS, width=Inches(5.5))
                    add_p("Figure 6.1: Next.js 15 Reactive Dashboard Interface", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=9)
                if os.path.exists(UI_SWAGGER):
                    p_img = doc.add_paragraph()
                    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p_img.add_run().add_picture(UI_SWAGGER, width=Inches(5.5))
                    add_p("Figure 6.2: Core API Interactive OpenAPI Documentation", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=9)

            elif sec_title.startswith("7.1"):
                add_p("Table 7.1: Comprehensive Automated Test Suite Execution Summary", bold=True, size=9.5)
                add_docx_table(TABLE_7_1_DATA)

            elif sec_title.startswith("8.3"):
                add_p("Table 8.1: Multi-Asset Performance Summary (5-Year Historical Walk-Forward Backtest)", bold=True, size=9.5)
                add_docx_table(TABLE_8_1_DATA)
                if os.path.exists(FIG_7_2):
                    p_img = doc.add_paragraph()
                    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p_img.add_run().add_picture(FIG_7_2, width=Inches(5.5))
                    add_p("Figure 8.1: Out-of-Sample Cumulative Returns Comparison", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=9)

            elif sec_title.startswith("8.4"):
                add_p("Table 8.2: Directional Accuracy and Trading Metrics Under Realistic Transaction Costs", bold=True, size=9.5)
                add_docx_table(TABLE_8_2_DATA)
                if os.path.exists(FIG_7_3):
                    p_img = doc.add_paragraph()
                    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p_img.add_run().add_picture(FIG_7_3, width=Inches(5.5))
                    add_p("Figure 8.2: Maximum Drawdown Mitigation Comparison", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=9)

            elif sec_title.startswith("8.6") and os.path.exists(FIG_7_4):
                p_img = doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.add_run().add_picture(FIG_7_4, width=Inches(5.5))
                add_p("Figure 8.3: Global SHAP Feature Importance Waterfall Plot", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, size=9)

        doc.add_page_break()

    # --- References ---
    add_heading_1("REFERENCES (IEEE STANDARDS)")
    for r in REFERENCES:
        add_p(r, size=9, space_after=4)
    doc.add_page_break()

    # --- Appendices ---
    for app_title, app_paragraphs in APPENDICES:
        add_heading_1(app_title)
        for p in app_paragraphs:
            add_p(p)
        if "APPENDIX C" in app_title:
            add_p("Table C.1: Production Machine Learning Hyperparameter Configurations", bold=True, size=9.5)
            add_docx_table(TABLE_C_1_DATA)
        doc.add_page_break()

    doc.save(OUT_DOCX)
    print("DOCX GENERATION COMPLETED SUCCESSFULLY:", OUT_DOCX)


# ==========================================
# PART 5: MAIN EXECUTION WORKFLOW
# ==========================================
def main():
    print("=================================================================")
    print("INVEST IQ FINAL VTU PROJECT REPORT COMPILATION")
    print("=================================================================")

    # Pass 1: Build draft PDF to measure layout and page numbers
    print("\n--- PASS 1: Compiling PDF to determine page layout ---")
    doc_draft = SimpleDocTemplate(
        OUT_PDF, pagesize=A4,
        leftMargin=90, rightMargin=72, topMargin=54, bottomMargin=54
    )
    story_draft = build_pdf_story()
    doc_draft.build(story_draft, canvasmaker=NumberedCanvas)

    # Scan generated PDF
    toc_pages, fig_pages, tbl_pages = scan_pdf_page_numbers(OUT_PDF)

    # Pass 2: Re-build PDF with exact, verified page numbers
    print("\n--- PASS 2: Compiling FINAL PDF with verified TOC & List pages ---")
    doc_final = SimpleDocTemplate(
        OUT_PDF, pagesize=A4,
        leftMargin=90, rightMargin=72, topMargin=54, bottomMargin=54
    )
    story_final = build_pdf_story(toc_pages, fig_pages, tbl_pages)
    doc_final.build(story_final, canvasmaker=NumberedCanvas)
    print("FINAL PDF READY:", OUT_PDF, f"({os.path.getsize(OUT_PDF):,} bytes)")

    # Build matching DOCX
    print("\n--- PASS 3: Compiling FINAL DOCX report ---")
    build_docx_report(toc_pages, fig_pages, tbl_pages)
    print("FINAL DOCX READY:", OUT_DOCX, f"({os.path.getsize(OUT_DOCX):,} bytes)")

    print("\n=================================================================")
    print("REPORT GENERATION COMPLETE AND VERIFIED!")
    print("=================================================================")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        traceback.print_exc()
        sys.exit(1)
