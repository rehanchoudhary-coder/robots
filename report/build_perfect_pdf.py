# -*- coding: utf-8 -*-
"""
RoboSim Major Project Report - Two-Pass PDF Generator
Calculates exact page numbers for TOC, List of Figures, List of Tables, and builds the final PDF.
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether, Preformatted
)
from reportlab.pdfgen import canvas
from reportlab.platypus.flowables import Flowable

from report_data import PROJECT_INFO, NOMENCLATURE, TABLES_DATA
from report_text import (
    ABSTRACT_TEXT, CHAPTER_1_TEXT, CHAPTER_2_TEXT, CHAPTER_3_TEXT,
    CHAPTER_4_TEXT, CHAPTER_5_TEXT, CHAPTER_6_TEXT, CHAPTER_7_TEXT,
    CHAPTER_8_TEXT, CHAPTER_9_TEXT, REFERENCES_LIST, APPENDIX_A_TEXT
)

ASSETS_DIR = r"C:\Users\REHAN CHOUDHARY\.gemini\antigravity\scratch\robots\report\assets"
OUTPUT_PDF = r"C:\Users\REHAN CHOUDHARY\.gemini\antigravity\scratch\robots\report\RoboSim_Major_Project_Report.pdf"

# Global dictionary to track page numbers across passes
PAGE_TARGETS = {}

class PageTracker(Flowable):
    def __init__(self, key):
        super(PageTracker, self).__init__()
        self.key = key
        self.width = 0
        self.height = 0

    def draw(self):
        page_num = self.canv._pageNumber
        PAGE_TARGETS[self.key] = page_num

class TwoPassNumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(TwoPassNumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(TwoPassNumberedCanvas, self).showPage()
        super(TwoPassNumberedCanvas, self).save()

    def draw_page_decorations(self, page_count):
        pno = self._pageNumber
        if pno == 1:
            return # Suppress on cover page
            
        self.saveState()
        self.setFont("Times-Roman", 8.5)
        self.setFillColor(colors.HexColor("#475569"))
        
        # Header
        header_text = "Somaiya Vidyavihar University  |  K. J. Somaiya School of Engineering  |  RoboSim"
        self.drawRightString(A4[0] - 72, A4[1] - 45, header_text)
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.6)
        self.line(72, A4[1] - 50, A4[0] - 72, A4[1] - 50)
        
        # Footer
        footer_text = "Department of Artificial Intelligence and Data Science  —  Major Project Report"
        self.drawString(72, 45, footer_text)
        self.line(72, 55, A4[0] - 72, 55)
        
        # Page numbering
        ch1_start = PAGE_TARGETS.get("ch1_start", 10)
        if pno < ch1_start:
            # Roman numerals i, ii, iii, iv, v...
            roman_numerals = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"]
            idx = pno - 2
            page_str = roman_numerals[idx] if 0 <= idx < len(roman_numerals) else str(pno)
        else:
            arabic_page = pno - ch1_start + 1
            page_str = str(arabic_page)
            
        self.drawRightString(A4[0] - 72, 45, page_str)
        self.restoreState()

def build_pdf_story(is_second_pass=False):
    base_styles = getSampleStyleSheet()
    
    body_style = ParagraphStyle(
        'AcademicBody',
        parent=base_styles['Normal'],
        fontName='Times-Roman',
        fontSize=10,
        leading=14,
        alignment=4,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=6
    )
    
    ch_title_style = ParagraphStyle(
        'ChapterTitle',
        parent=base_styles['Normal'],
        fontName='Times-Bold',
        fontSize=16,
        leading=20,
        alignment=1,
        textColor=colors.HexColor('#0F172A'),
        spaceBefore=10,
        spaceAfter=12
    )
    
    sec_title_style = ParagraphStyle(
        'SectionTitle',
        parent=base_styles['Normal'],
        fontName='Times-Bold',
        fontSize=12,
        leading=16,
        alignment=0,
        textColor=colors.HexColor('#1E293B'),
        spaceBefore=12,
        spaceAfter=4,
        keepWithNext=True
    )
    
    caption_style = ParagraphStyle(
        'CaptionStyle',
        parent=base_styles['Normal'],
        fontName='Times-Italic',
        fontSize=9,
        leading=12,
        alignment=1,
        textColor=colors.HexColor('#334155'),
        spaceBefore=4,
        spaceAfter=10
    )
    
    tbl_caption_style = ParagraphStyle(
        'TableCaptionStyle',
        parent=base_styles['Normal'],
        fontName='Times-Bold',
        fontSize=9.5,
        leading=13,
        alignment=0,
        textColor=colors.HexColor('#0F172A'),
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True
    )
    
    tbl_header_style = ParagraphStyle(
        'TblHeaderStyle',
        parent=base_styles['Normal'],
        fontName='Times-Bold',
        fontSize=8,
        leading=10,
        alignment=1,
        textColor=colors.white
    )
    
    tbl_cell_style = ParagraphStyle(
        'TblCellStyle',
        parent=base_styles['Normal'],
        fontName='Times-Roman',
        fontSize=7.5,
        leading=10,
        alignment=0,
        textColor=colors.HexColor('#1E293B')
    )
    
    callout_style = ParagraphStyle(
        'CalloutStyle',
        parent=base_styles['Normal'],
        fontName='Times-Italic',
        fontSize=9.5,
        leading=13.5,
        alignment=4,
        textColor=colors.HexColor('#0F172A')
    )
    
    story = []
    
    def get_pg(key, default=1):
        raw = PAGE_TARGETS.get(key, default)
        if isinstance(raw, str):
            try:
                raw = int(raw)
            except ValueError:
                return raw
        ch1_start = PAGE_TARGETS.get("ch1_start", 10)
        if raw < ch1_start:
            roman_numerals = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix"]
            idx = raw - 2
            return roman_numerals[idx] if 0 <= idx < len(roman_numerals) else str(raw)
        return str(raw - ch1_start + 1)
    
    # ----------------- COVER PAGE -----------------
    story.append(PageTracker("cover_page"))
    story.append(Paragraph("<b>SOMAIYA VIDYAVIHAR UNIVERSITY</b>", ParagraphStyle('U1', parent=ch_title_style, fontSize=14, leading=17)))
    story.append(Paragraph("<b>K. J. SOMAIYA SCHOOL OF ENGINEERING, MUMBAI</b>", ParagraphStyle('U2', parent=ch_title_style, fontSize=12, leading=15, textColor=colors.HexColor('#1E293B'))))
    story.append(Paragraph("<b>DEPARTMENT OF ARTIFICIAL INTELLIGENCE AND DATA SCIENCE</b>", ParagraphStyle('U3', parent=ch_title_style, fontSize=10.5, leading=14, textColor=colors.HexColor('#475569'))))
    story.append(Spacer(1, 10))
    
    logo_path = os.path.join(ASSETS_DIR, "somaiya_logo.jpeg")
    if os.path.exists(logo_path):
        story.append(Image(logo_path, width=1.6*inch, height=1.6*inch))
        story.append(Spacer(1, 14))
        
    story.append(Paragraph("A MAJOR PROJECT REPORT ON", ParagraphStyle('Sub', parent=ch_title_style, fontSize=11, leading=14)))
    story.append(Paragraph(f"<b>{PROJECT_INFO['title'].upper()}</b>", ParagraphStyle('TMain', parent=ch_title_style, fontSize=14, leading=18, textColor=colors.HexColor('#0284C7'))))
    story.append(Spacer(1, 10))
    
    meta_p = (
        f"Submitted in partial fulfilment of the requirements for the degree of<br/>"
        f"<b>{PROJECT_INFO['degree']}</b><br/><br/>"
        f"Submitted by<br/>"
        f"<b>{PROJECT_INFO['students'][0]['name']}</b>  (Roll No. {PROJECT_INFO['students'][0]['roll']})<br/>"
        f"<b>{PROJECT_INFO['students'][1]['name']}</b>  (Roll No. {PROJECT_INFO['students'][1]['roll']})<br/><br/>"
        f"Project Group: <b>{PROJECT_INFO['group_id']}</b><br/><br/>"
        f"Under the Guidance of<br/>"
        f"<b>{PROJECT_INFO['guide']}</b><br/>"
        f"Assistant Professor, Department of AI & Data Science<br/><br/>"
        f"Academic Year: {PROJECT_INFO['academic_year']}"
    )
    story.append(Paragraph(meta_p, ParagraphStyle('Meta', parent=ch_title_style, fontSize=10, leading=13.5, fontName='Times-Roman')))
    story.append(PageBreak())
    
    # ----------------- CERTIFICATE -----------------
    story.append(PageTracker("certificate_page"))
    story.append(Paragraph("<b>CERTIFICATE</b>", ch_title_style))
    cert_text = (
        f"This is to certify that the project entitled \"<b>{PROJECT_INFO['title']}</b>\" is a bonafide record of the "
        f"work carried out by <b>{PROJECT_INFO['students'][0]['name']}</b> (Roll No. {PROJECT_INFO['students'][0]['roll']}) "
        f"and <b>{PROJECT_INFO['students'][1]['name']}</b> (Roll No. {PROJECT_INFO['students'][1]['roll']}) under my guidance "
        f"and supervision, in partial fulfilment of the requirements for the award of the degree of <b>{PROJECT_INFO['degree']}</b> "
        f"of {PROJECT_INFO['university']} during the academic year {PROJECT_INFO['academic_year']}."
    )
    story.append(Paragraph(cert_text, ParagraphStyle('Cert', parent=body_style, fontSize=10.5, leading=15)))
    story.append(Spacer(1, 35))
    
    sig_data = [
        [Paragraph(f"______________________<br/><b>{PROJECT_INFO['guide']}</b><br/>Project Guide", tbl_cell_style),
         Paragraph(f"______________________<br/><b>{PROJECT_INFO['hod']}</b><br/>Head of Department", tbl_cell_style)],
        [Paragraph("<br/><br/>______________________<br/><b>Internal Examiner</b>", tbl_cell_style),
         Paragraph("<br/><br/>______________________<br/><b>External Examiner</b>", tbl_cell_style)]
    ]
    sig_tbl = Table(sig_data, colWidths=[220, 220])
    sig_tbl.setStyle(TableStyle([('ALIGN', (0,0), (-1,-1), 'CENTER'), ('VALIGN', (0,0), (-1,-1), 'MIDDLE')]))
    story.append(sig_tbl)
    story.append(PageBreak())
    
    # ----------------- DECLARATION -----------------
    story.append(PageTracker("declaration_page"))
    story.append(Paragraph("<b>DECLARATION</b>", ch_title_style))
    dec_text = (
        "We declare that this written submission represents our own ideas in our own words and, where the ideas "
        "or words of others have been included, we have adequately cited and referenced the original sources. "
        "We also declare that we have adhered to all principles of academic honesty and integrity and have not "
        "misrepresented, fabricated or falsified any idea, data, fact or source in our submission. We understand "
        "that any violation of the above will be cause for disciplinary action by the Institute and can also "
        "evoke penal action from the sources which have thus not been properly cited.<br/><br/>"
        "Place: Mumbai<br/>Date: November 2026"
    )
    story.append(Paragraph(dec_text, ParagraphStyle('Dec', parent=body_style, fontSize=10.5, leading=15)))
    story.append(Spacer(1, 40))
    
    st_sig = [
        [Paragraph(f"______________________<br/><b>{PROJECT_INFO['students'][0]['name']}</b><br/>Roll No. {PROJECT_INFO['students'][0]['roll']}", tbl_cell_style),
         Paragraph(f"______________________<br/><b>{PROJECT_INFO['students'][1]['name']}</b><br/>Roll No. {PROJECT_INFO['students'][1]['roll']}", tbl_cell_style)]
    ]
    st_tbl = Table(st_sig, colWidths=[220, 220])
    st_tbl.setStyle(TableStyle([('ALIGN', (0,0), (-1,-1), 'CENTER')]))
    story.append(st_tbl)
    story.append(PageBreak())
    
    # ----------------- ABSTRACT -----------------
    story.append(PageTracker("abstract_page"))
    story.append(Paragraph("<b>ABSTRACT</b>", ch_title_style))
    story.append(Paragraph(ABSTRACT_TEXT, ParagraphStyle('Abs', parent=body_style, fontSize=10, leading=14.5)))
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "<b>Keywords:</b> <i>Autonomous Mobile Robots (AMRs), Budget-Constrained Optimization, Multi-Rule Compatibility Validation, "
        "Webots 3D Physics Simulation, Greedy Knapsack Heuristics, Dynamic Hardware Schematics, Machine Learning Performance Prediction, "
        "Bill of Materials (BOM).</i>",
        body_style
    ))
    story.append(PageBreak())
    
    # ----------------- CONTENTS -----------------
    story.append(PageTracker("contents_page"))
    story.append(Paragraph("<b>CONTENTS</b>", ch_title_style))
    toc_data = [
        ("List of Figures", get_pg("figures_page", "i")),
        ("List of Tables", get_pg("tables_page", "ii")),
        ("Nomenclature", get_pg("nomen_page", "iii")),
        ("Chapter 1  Introduction", get_pg("ch1_start", "1")),
        ("  1.1 Background", get_pg("sec_1_1", "1")),
        ("  1.2 Motivation", get_pg("sec_1_2", "2")),
        ("  1.3 Problem Statement", get_pg("sec_1_3", "3")),
        ("  1.4 Scope of the Work", get_pg("sec_1_4", "3")),
        ("  1.5 Organisation of the Report", get_pg("sec_1_5", "4")),
        ("  1.6 Summary", get_pg("sec_1_6", "4")),
        ("Chapter 2  Literature Survey", get_pg("ch2_start", "5")),
        ("  2.1 Overview of Robot Simulation and Component Selection", get_pg("sec_2_1", "5")),
        ("  2.2 Evolution of Robot Simulation & Design Frameworks", get_pg("sec_2_2", "5")),
        ("  2.3 Comparative Analysis of Existing Work", get_pg("sec_2_3", "7")),
        ("  2.4 Machine Learning and Real-Time Physics in Robotics", get_pg("sec_2_4", "8")),
        ("  2.5 Research Gaps", get_pg("sec_2_5", "9")),
        ("  2.6 Objectives of the Project", get_pg("sec_2_6", "9")),
        ("  2.7 Summary", get_pg("sec_2_7", "10")),
        ("Chapter 3  Software Project Management Plan", get_pg("ch3_start", "11")),
        ("  3.1 Introduction", get_pg("sec_3_1", "11")),
        ("  3.2 Project Organisation", get_pg("sec_3_2", "11")),
        ("  3.3 Managerial Process", get_pg("sec_3_3", "12")),
        ("  3.4 Technical Process", get_pg("sec_3_4", "12")),
        ("  3.5 Work Packages and Schedule", get_pg("sec_3_5", "13")),
        ("  3.6 Resource Requirements", get_pg("sec_3_6", "14")),
        ("  3.7 Risk Management", get_pg("sec_3_7", "15")),
        ("  3.8 Quality and Configuration Management", get_pg("sec_3_8", "16")),
        ("  3.9 Summary", get_pg("sec_3_9", "16")),
        ("Chapter 4  Software Requirement Specification", get_pg("ch4_start", "17")),
        ("  4.1 Introduction", get_pg("sec_4_1", "17")),
        ("  4.2 Overall Description", get_pg("sec_4_2", "17")),
        ("  4.3 Specific Requirements", get_pg("sec_4_3", "18")),
        ("  4.4 Use Case Model", get_pg("sec_4_4", "20")),
        ("  4.5 Business Rules and Data Requirements", get_pg("sec_4_5", "21")),
        ("  4.6 Summary", get_pg("sec_4_6", "22")),
        ("Chapter 5  Software Design Document", get_pg("ch5_start", "23")),
        ("  5.1 Introduction", get_pg("sec_5_1", "23")),
        ("  5.2 Architectural Design", get_pg("sec_5_2", "23")),
        ("  5.3 Detailed Component Design", get_pg("sec_5_3", "25")),
        ("  5.4 Data Design", get_pg("sec_5_4", "30")),
        ("  5.5 User Interface Design", get_pg("sec_5_5", "30")),
        ("  5.6 Design Trade-offs", get_pg("sec_5_6", "31")),
        ("  5.7 Summary", get_pg("sec_5_7", "32")),
        ("Chapter 6  Implementation", get_pg("ch6_start", "33")),
        ("  6.1 Introduction", get_pg("sec_6_1", "33")),
        ("  6.2 Implementation Environment and Tools", get_pg("sec_6_2", "33")),
        ("  6.3 Component Dataset and Engineering Catalog", get_pg("sec_6_3", "34")),
        ("  6.4 Component Validation Engine (Feature 1)", get_pg("sec_6_4", "35")),
        ("  6.5 Dynamic Block Diagram Generation (Feature 2)", get_pg("sec_6_5", "36")),
        ("  6.6 Datasheet Integration and Verification (Feature 3)", get_pg("sec_6_6", "37")),
        ("  6.7 Environment Management and Kinematic Modeling", get_pg("sec_6_7", "37")),
        ("  6.8 Webots 3D Simulation & Independent Coordinates (Feature 4)", get_pg("sec_6_8", "38")),
        ("  6.9 Machine Learning Model Selection & Prediction (Feature 5)", get_pg("sec_6_9", "39")),
        ("  6.10 2-Environment × 3-Budget Automated Pipeline (Feature 6)", get_pg("sec_6_10", "40")),
        ("  6.11 Algorithms and Pseudo Code", get_pg("sec_6_11", "41")),
        ("  6.12 Summary", get_pg("sec_6_12", "45")),
        ("Chapter 7  Software Test Document", get_pg("ch7_start", "46")),
        ("  7.1 Introduction", get_pg("sec_7_1", "46")),
        ("  7.2 Test Plan", get_pg("sec_7_2", "46")),
        ("  7.3 Test Cases", get_pg("sec_7_3", "47")),
        ("  7.4 Requirement Traceability", get_pg("sec_7_4", "49")),
        ("  7.5 Test Results and Defects", get_pg("sec_7_5", "50")),
        ("  7.6 Summary", get_pg("sec_7_6", "51")),
        ("Chapter 8  Result and Discussion", get_pg("ch8_start", "52")),
        ("  8.1 Experimental Setup", get_pg("sec_8_1", "52")),
        ("  8.2 Evaluation Metrics", get_pg("sec_8_2", "52")),
        ("  8.3 Component Selection and BOM Generation Results", get_pg("sec_8_3", "53")),
        ("  8.4 Validation Engine and Rule-Checking Evaluation", get_pg("sec_8_4", "54")),
        ("  8.5 Dynamic Block Diagram & Datasheet Usability Results", get_pg("sec_8_5", "54")),
        ("  8.6 Webots 3D Simulation & Dual-Robot Trajectory Results", get_pg("sec_8_6", "55")),
        ("  8.7 ML Model Evaluation & Regression Comparison", get_pg("sec_8_7", "56")),
        ("  8.8 Automated 6-Scenario Pipeline (2x3 Matrix) Results", get_pg("sec_8_8", "57")),
        ("  8.9 Discussion and Challenges", get_pg("sec_8_9", "58")),
        ("  8.10 Summary", get_pg("sec_8_10", "59")),
        ("Chapter 9  Conclusion and Future Work", get_pg("ch9_start", "60")),
        ("  9.1 Conclusion", get_pg("sec_9_1", "60")),
        ("  9.2 Future Scope", get_pg("sec_9_2", "61")),
        ("  9.3 Summary", get_pg("sec_9_3", "62")),
        ("References", get_pg("ref_start", "63")),
        ("Appendix A  Validation Rules and BOM JSON Schema", get_pg("app_a_start", "65")),
        ("Appendix B  Component Inventory and Datasheet Catalog", get_pg("app_b_start", "67"))
    ]
    for title, pno in toc_data:
        dots = " ." * int((80 - len(title) - len(str(pno))) / 2)
        weight = "<b>" if title.startswith("Chapter") or title in ["List of Figures", "List of Tables", "Nomenclature", "References", "Appendix A", "Appendix B"] else ""
        end_weight = "</b>" if weight else ""
        story.append(Paragraph(f"{weight}{title} {dots} {pno}{end_weight}", ParagraphStyle('TOCItem', parent=body_style, fontSize=8, leading=10)))
    story.append(PageBreak())
    
    # ----------------- LIST OF FIGURES -----------------
    story.append(PageTracker("figures_page"))
    story.append(Paragraph("<b>LIST OF FIGURES</b>", ch_title_style))
    fig_entries = [
        ("Fig. 2.1  Three generations of robot simulation and design frameworks", get_pg("fig_2_1", "6")),
        ("Fig. 2.2  Headline metrics reported by selected studies and RoboSim", get_pg("fig_2_2", "8")),
        ("Fig. 3.1  Implementation schedule: planning and module development (Gantt chart)", get_pg("fig_3_1", "13")),
        ("Fig. 3.2  Implementation schedule: testing, simulation and documentation (Gantt chart)", get_pg("fig_3_2", "14")),
        ("Fig. 4.1  Use case diagram of the RoboSim system", get_pg("fig_4_1", "20")),
        ("Fig. 5.1  Layered architecture of the RoboSim platform", get_pg("fig_5_1", "24")),
        ("Fig. 5.2  RoboSim 6-stage intelligent processing architecture", get_pg("fig_5_2", "25")),
        ("Fig. 5.3  Entity-relationship diagram of RoboSim data architecture", get_pg("fig_5_3", "26")),
        ("Fig. 5.4  Data flow diagram, level 0 (context diagram)", get_pg("fig_5_4", "27")),
        ("Fig. 5.5  Data flow diagram, level 1", get_pg("fig_5_5", "28")),
        ("Fig. 5.6  Class diagram of the main RoboSim modules", get_pg("fig_5_6", "29")),
        ("Fig. 5.7  Sequence diagram of budget recommendation and simulation execution", get_pg("fig_5_7", "30")),
        ("Fig. 5.8  Flowchart of the end-to-end RoboSim execution workflow", get_pg("fig_5_8", "31")),
        ("Fig. 6.1  Webots 3D simulation with independent Start/Goal coordinates for Robot 1 and Robot 2", get_pg("fig_6_1", "38")),
        ("Fig. 6.2  Dynamic hardware architecture block diagram synthesized by RoboSim", get_pg("fig_6_2", "36")),
        ("Fig. 6.3  Machine Learning Model Selection and Prediction Engine architecture", get_pg("fig_6_3", "39")),
        ("Fig. 8.1  Machine learning model performance comparison across regression metrics", get_pg("fig_8_1", "56")),
        ("Fig. 8.2  Benchmark results across the 2-Environment × 3-Budget automated pipeline", get_pg("fig_8_2", "57"))
    ]
    for title, pno in fig_entries:
        dots = " ." * int((80 - len(title) - len(str(pno))) / 2)
        story.append(Paragraph(f"{title} {dots} {pno}", ParagraphStyle('FigItem', parent=body_style, fontSize=8, leading=10.5)))
    story.append(PageBreak())
    
    # ----------------- LIST OF TABLES -----------------
    story.append(PageTracker("tables_page"))
    story.append(Paragraph("<b>LIST OF TABLES</b>", ch_title_style))
    tbl_entries = [
        ("TABLE 2.1  Comparison of the surveyed primary studies with RoboSim", get_pg("tbl_2_1", "7")),
        ("TABLE 3.1  Project team and functional responsibilities", get_pg("tbl_3_1", "11")),
        ("TABLE 3.2  Technologies planned and implemented across the engineering stack", get_pg("tbl_3_2", "12")),
        ("TABLE 3.3  Work packages, schedule allocation, and deliverable status", get_pg("tbl_3_3", "13")),
        ("TABLE 3.4  Hardware and software resources utilized in development", get_pg("tbl_3_4", "14")),
        ("TABLE 3.5  Software engineering risk register and mitigation protocols", get_pg("tbl_3_5", "15")),
        ("TABLE 4.1  Comprehensive functional requirements specification (FR-01 to FR-15)", get_pg("tbl_4_1", "18")),
        ("TABLE 4.2  Non-functional requirements specification (NFR-01 to NFR-08)", get_pg("tbl_4_2", "19")),
        ("TABLE 4.3  Description of primary use cases in RoboSim", get_pg("tbl_4_3", "20")),
        ("TABLE 5.1  Main data fields and database schema attributes of a robot component record", get_pg("tbl_5_1", "26")),
        ("TABLE 5.2  Software architectural modules and functional responsibilities", get_pg("tbl_5_2", "29")),
        ("TABLE 6.1  Detailed software implementation tools, libraries, and frameworks", get_pg("tbl_6_1", "33")),
        ("TABLE 7.1  Software test cases, execution procedures, and verification results", get_pg("tbl_7_1", "47")),
        ("TABLE 7.2  Defect log, severity classification, and corrective engineering actions", get_pg("tbl_7_2", "50")),
        ("TABLE 8.1  System evaluation metrics and mathematical definitions", get_pg("tbl_8_1", "52")),
        ("TABLE 8.2  Machine learning model performance comparison across regression metrics", get_pg("tbl_8_2", "56")),
        ("TABLE 8.3  Experimental evaluation of the 6-Scenario Automated Pipeline", get_pg("tbl_8_3", "57")),
        ("TABLE 8.4  Comparative feature analysis between Recommended Robot 1 and Baseline Robot 2", get_pg("tbl_8_4", "55")),
        ("TABLE A.1  Comprehensive multi-rule engineering validation rules matrix", get_pg("tbl_a_1", "65")),
        ("TABLE B.1  Complete component inventory with verified manufacturer specifications", get_pg("tbl_b_1", "67"))
    ]
    for title, pno in tbl_entries:
        dots = " ." * int((80 - len(title) - len(str(pno))) / 2)
        story.append(Paragraph(f"{title} {dots} {pno}", ParagraphStyle('TblItem', parent=body_style, fontSize=8, leading=10.5)))
    story.append(PageBreak())
    
    # ----------------- NOMENCLATURE -----------------
    story.append(PageTracker("nomen_page"))
    story.append(Paragraph("<b>NOMENCLATURE</b>", ch_title_style))
    nom_rows = [[Paragraph("<b>Abbreviation</b>", tbl_header_style), Paragraph("<b>Full Form</b>", tbl_header_style)]]
    for abbr, full in NOMENCLATURE:
        nom_rows.append([Paragraph(f"<b>{abbr}</b>", tbl_cell_style), Paragraph(full, tbl_cell_style)])
    nom_tbl = Table(nom_rows, colWidths=[120, 330])
    nom_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0F172A')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#FFFFFF'), colors.HexColor('#F8FAFC')]),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
    ]))
    story.append(nom_tbl)
    story.append(PageBreak())
    
    # ----------------- CHAPTERS BUILDER -----------------
    chapters = [
        ("ch1_start", CHAPTER_1_TEXT, [], [], "sec_1_"),
        ("ch2_start", CHAPTER_2_TEXT, 
         [("fig_2_1_generations.png", "Fig. 2.1  Three generations of robot simulation and design frameworks", "fig_2_1"),
          ("fig_2_2_metrics.png", "Fig. 2.2  Headline metrics reported by selected studies and RoboSim", "fig_2_2")],
         [(TABLES_DATA["T2_1"], "tbl_2_1")], "sec_2_"),
        ("ch3_start", CHAPTER_3_TEXT,
         [("fig_3_1_gantt_phase1.png", "Fig. 3.1  Implementation schedule: planning and module development (Gantt chart)", "fig_3_1"),
          ("fig_3_2_gantt_phase2.png", "Fig. 3.2  Implementation schedule: testing, simulation and documentation (Gantt chart)", "fig_3_2")],
         [(TABLES_DATA["T3_1"], "tbl_3_1"), (TABLES_DATA["T3_2"], "tbl_3_2"), (TABLES_DATA["T3_3"], "tbl_3_3"), (TABLES_DATA["T3_4"], "tbl_3_4"), (TABLES_DATA["T3_5"], "tbl_3_5")], "sec_3_"),
        ("ch4_start", CHAPTER_4_TEXT,
         [("fig_4_1_use_case.png", "Fig. 4.1  Use case diagram of the RoboSim system", "fig_4_1")],
         [(TABLES_DATA["T4_1"], "tbl_4_1"), (TABLES_DATA["T4_2"], "tbl_4_2"), (TABLES_DATA["T4_3"], "tbl_4_3")], "sec_4_"),
        ("ch5_start", CHAPTER_5_TEXT,
         [("fig_5_1_layered_arch.png", "Fig. 5.1  Layered architecture of the RoboSim platform", "fig_5_1"),
          ("fig_5_2_pipeline_arch.png", "Fig. 5.2  RoboSim 6-stage intelligent processing architecture", "fig_5_2"),
          ("fig_5_3_erd.png", "Fig. 5.3  Entity-relationship diagram of RoboSim data architecture", "fig_5_3"),
          ("fig_5_4_dfd_level0.png", "Fig. 5.4  Data flow diagram, level 0 (context diagram)", "fig_5_4"),
          ("fig_5_5_dfd_level1.png", "Fig. 5.5  Data flow diagram, level 1", "fig_5_5"),
          ("fig_5_6_class_diagram.png", "Fig. 5.6  Class diagram of the main RoboSim modules", "fig_5_6"),
          ("fig_5_7_sequence_diagram.png", "Fig. 5.7  Sequence diagram of budget recommendation and simulation execution", "fig_5_7"),
          ("fig_5_8_flowchart.png", "Fig. 5.8  Flowchart of the end-to-end RoboSim execution workflow", "fig_5_8")],
         [(TABLES_DATA["T5_1"], "tbl_5_1"), (TABLES_DATA["T5_2"], "tbl_5_2")], "sec_5_"),
        ("ch6_start", CHAPTER_6_TEXT,
         [("fig_6_2_block_diagram.png", "Fig. 6.2  Dynamic hardware architecture block diagram synthesized by RoboSim", "fig_6_2"),
          ("fig_6_1_webots_ui.png", "Fig. 6.1  Webots 3D simulation with independent Start/Goal coordinates for Robot 1 and Robot 2", "fig_6_1"),
          ("fig_6_3_ml_dashboard.png", "Fig. 6.3  Machine Learning Model Selection and Prediction Engine architecture", "fig_6_3")],
         [(TABLES_DATA["T6_1"], "tbl_6_1")], "sec_6_"),
        ("ch7_start", CHAPTER_7_TEXT, [], 
         [(TABLES_DATA["T7_1"], "tbl_7_1"), (TABLES_DATA["T7_2"], "tbl_7_2")], "sec_7_"),
        ("ch8_start", CHAPTER_8_TEXT,
         [("fig_8_1_ml_comparison.png", "Fig. 8.1  Machine learning model performance comparison across regression metrics", "fig_8_1"),
          ("fig_8_2_scenario_comparison.png", "Fig. 8.2  Benchmark results across the 2-Environment × 3-Budget automated pipeline", "fig_8_2")],
         [(TABLES_DATA["T8_1"], "tbl_8_1"), (TABLES_DATA["T8_4"], "tbl_8_4"), (TABLES_DATA["T8_2"], "tbl_8_2"), (TABLES_DATA["T8_3"], "tbl_8_3")], "sec_8_"),
        ("ch9_start", CHAPTER_9_TEXT, [], [], "sec_9_")
    ]
    
    for ch_key, ch_data, fig_list, tbl_list, sec_prefix in chapters:
        story.append(PageTracker(ch_key))
        story.append(Paragraph(f"<b>{ch_data['title']}</b>", ch_title_style))
        
        # Callout box
        callout_tbl = Table([[Paragraph(ch_data['callout'], callout_style)]], colWidths=[450])
        callout_tbl.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F0F9FF')),
            ('LINEBEFORE', (0,0), (0,0), 3, colors.HexColor('#0284C7')),
            ('TOPPADDING', (0,0), (-1,-1), 6),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('LEFTPADDING', (0,0), (-1,-1), 10),
            ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ]))
        story.append(callout_tbl)
        story.append(Spacer(1, 10))
        
        # Sections
        sec_num = 1
        for s_title, s_content in ch_data["sections"]:
            story.append(PageTracker(f"{sec_prefix}{sec_num}"))
            story.append(Paragraph(f"<b>{s_title}</b>", sec_title_style))
            
            for para in s_content.split("\n\n"):
                if para.strip().startswith("----------------------------------------------------------------------------------------------------"):
                    algo_lines = para.strip().split("\n")
                    algo_p = "<br/>".join([f"&nbsp;&nbsp;{l}" if not l.startswith("ALGO") and not l.startswith("---") else f"<b>{l}</b>" for l in algo_lines])
                    algo_tbl = Table([[Paragraph(algo_p, ParagraphStyle('Algo', parent=body_style, fontName='Courier', fontSize=7, leading=9.5))]], colWidths=[450])
                    algo_tbl.setStyle(TableStyle([
                        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
                        ('BOX', (0,0), (-1,-1), 0.8, colors.HexColor('#94A3B8')),
                        ('LINEBEFORE', (0,0), (0,0), 2.5, colors.HexColor('#2563EB')),
                        ('TOPPADDING', (0,0), (-1,-1), 6),
                        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
                        ('LEFTPADDING', (0,0), (-1,-1), 8),
                        ('RIGHTPADDING', (0,0), (-1,-1), 8),
                    ]))
                    story.append(algo_tbl)
                    story.append(Spacer(1, 6))
                else:
                    story.append(Paragraph(para.strip(), body_style))
            sec_num += 1
                    
        # Tables
        for tdata, tkey in tbl_list:
            story.append(PageTracker(tkey))
            story.append(Paragraph(f"<b>{tdata['title']}</b>", tbl_caption_style))
            t_rows = [[Paragraph(f"<b>{h}</b>", tbl_header_style) for h in tdata["headers"]]]
            for row in tdata["rows"]:
                t_rows.append([Paragraph(str(val), tbl_cell_style) for val in row])
                
            num_cols = len(tdata["headers"])
            col_w = 450.0 / num_cols
            r_tbl = Table(t_rows, colWidths=[col_w]*num_cols)
            r_tbl.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0F172A')),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
                ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#FFFFFF'), colors.HexColor('#F8FAFC')]),
                ('TOPPADDING', (0,0), (-1,-1), 3),
                ('BOTTOMPADDING', (0,0), (-1,-1), 3),
            ]))
            story.append(r_tbl)
            story.append(Spacer(1, 8))
            
        # Figures
        for img_name, fig_cap, fkey in fig_list:
            img_path = os.path.join(ASSETS_DIR, img_name)
            if os.path.exists(img_path):
                story.append(PageTracker(fkey))
                story.append(Image(img_path, width=5.8*inch, height=2.8*inch))
                story.append(Paragraph(f"<i>{fig_cap}</i>", caption_style))
                story.append(Spacer(1, 6))
                
        story.append(PageBreak())
        
    # ----------------- REFERENCES -----------------
    story.append(PageTracker("ref_start"))
    story.append(Paragraph("<b>REFERENCES</b>", ch_title_style))
    for ref_entry in REFERENCES_LIST:
        story.append(Paragraph(ref_entry, ParagraphStyle('Ref', parent=body_style, fontSize=8.5, leading=12)))
    story.append(PageBreak())
    
    # ----------------- APPENDICES -----------------
    story.append(PageTracker("app_a_start"))
    story.append(Paragraph("<b>APPENDIX A: VALIDATION RULES & BOM SCHEMA</b>", ch_title_style))
    for para in APPENDIX_A_TEXT.split("\n\n"):
        if para.strip().startswith("{"):
            story.append(Preformatted(para.strip(), ParagraphStyle('JSON', fontName='Courier', fontSize=7, leading=9)))
        else:
            story.append(Paragraph(para.strip(), body_style))
            
    story.append(Spacer(1, 10))
    story.append(PageTracker("tbl_a_1"))
    story.append(Paragraph(f"<b>{TABLES_DATA['TA_1']['title']}</b>", tbl_caption_style))
    ta_rows = [[Paragraph(f"<b>{h}</b>", tbl_header_style) for h in TABLES_DATA['TA_1']["headers"]]]
    for row in TABLES_DATA['TA_1']["rows"]:
        ta_rows.append([Paragraph(str(val), tbl_cell_style) for val in row])
    ta_tbl = Table(ta_rows, colWidths=[65, 80, 110, 65, 130])
    ta_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0F172A')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#FFFFFF'), colors.HexColor('#F8FAFC')]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(ta_tbl)
    story.append(PageBreak())
    
    story.append(PageTracker("app_b_start"))
    story.append(Paragraph("<b>APPENDIX B: COMPONENT INVENTORY & DATASHEETS</b>", ch_title_style))
    story.append(PageTracker("tbl_b_1"))
    story.append(Paragraph(f"<b>{TABLES_DATA['TB_1']['title']}</b>", tbl_caption_style))
    tb_rows = [[Paragraph(f"<b>{h}</b>", tbl_header_style) for h in TABLES_DATA['TB_1']["headers"]]]
    for row in TABLES_DATA['TB_1']["rows"]:
        tb_rows.append([Paragraph(str(val), tbl_cell_style) for val in row])
    tb_tbl = Table(tb_rows, colWidths=[90, 65, 45, 55, 50, 45, 50, 50])
    tb_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0F172A')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#FFFFFF'), colors.HexColor('#F8FAFC')]),
        ('TOPPADDING', (0,0), (-1,-1), 2.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
    ]))
    story.append(tb_tbl)
    
    return story

def generate_two_pass_pdf():
    print("Executing Pass 1: Recording layout and page targets...")
    doc = SimpleDocTemplate(OUTPUT_PDF, pagesize=A4, leftMargin=72, rightMargin=72, topMargin=72, bottomMargin=72)
    story_pass1 = build_pdf_story(is_second_pass=False)
    doc.build(story_pass1, canvasmaker=TwoPassNumberedCanvas)
    
    print(f"Pass 1 complete. Found {len(PAGE_TARGETS)} page targets.")
    print(f"Chapter 1 starts on page: {PAGE_TARGETS.get('ch1_start')}")
    
    print("Executing Pass 2: Generating final PDF with exact synchronized page numbers...")
    doc = SimpleDocTemplate(OUTPUT_PDF, pagesize=A4, leftMargin=72, rightMargin=72, topMargin=72, bottomMargin=72)
    story_pass2 = build_pdf_story(is_second_pass=True)
    doc.build(story_pass2, canvasmaker=TwoPassNumberedCanvas)
    print(f"RoboSim Major Project Report PDF compiled successfully: {OUTPUT_PDF}")

if __name__ == "__main__":
    generate_two_pass_pdf()
