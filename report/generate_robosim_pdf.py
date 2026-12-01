# -*- coding: utf-8 -*-
"""
RoboSim Major Project Report - PDF Generator
Builds the complete academic PDF report matching Group 9 format using ReportLab.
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

from report_data import PROJECT_INFO, NOMENCLATURE, TABLES_DATA
from report_text import (
    ABSTRACT_TEXT, CHAPTER_1_TEXT, CHAPTER_2_TEXT, CHAPTER_3_TEXT,
    CHAPTER_4_TEXT, CHAPTER_5_TEXT, CHAPTER_6_TEXT, CHAPTER_7_TEXT,
    CHAPTER_8_TEXT, CHAPTER_9_TEXT, REFERENCES_LIST, APPENDIX_A_TEXT
)

ASSETS_DIR = r"C:\Users\REHAN CHOUDHARY\.gemini\antigravity\scratch\robots\report\assets"
OUTPUT_PDF = r"C:\Users\REHAN CHOUDHARY\.gemini\antigravity\scratch\robots\report\RoboSim_Major_Project_Report.pdf"

class AcademicNumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas for dynamic running headers and footers with page numbering.
    Roman numerals for front matter (pages 2 to 7), Arabic numerals for chapters (page 8 onwards).
    """
    def __init__(self, *args, **kwargs):
        super(AcademicNumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(AcademicNumberedCanvas, self).showPage()
        super(AcademicNumberedCanvas, self).save()

    def draw_page_decorations(self, page_count):
        pno = self._pageNumber
        if pno == 1:
            # Suppress header and footer on cover page
            return
            
        self.saveState()
        self.setFont("Times-Roman", 8.5)
        self.setFillColor(colors.HexColor("#475569"))
        
        # Running Header
        header_text = "Somaiya Vidyavihar University  |  K. J. Somaiya School of Engineering  |  RoboSim"
        self.drawRightString(A4[0] - 72, A4[1] - 45, header_text)
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.6)
        self.line(72, A4[1] - 50, A4[0] - 72, A4[1] - 50)
        
        # Running Footer
        footer_text = "Department of Artificial Intelligence and Data Science  —  Major Project Report"
        self.drawString(72, 45, footer_text)
        self.line(72, 55, A4[0] - 72, 55)
        
        # Page numbering: front matter (2..7) gets Roman i..vi, chapter pages get Arabic 1..N
        if pno <= 7:
            roman_map = {2: "Certificate", 3: "Declaration", 4: "Abstract", 5: "Contents", 6: "List of Figures", 7: "Nomenclature"}
            page_str = roman_map.get(pno, str(pno))
        else:
            arabic_page = pno - 7
            page_str = f"Page {arabic_page}"
            
        self.drawRightString(A4[0] - 72, 45, page_str)
        self.restoreState()

def build_pdf_document():
    print("Building RoboSim Major Project Report PDF...")
    doc = SimpleDocTemplate(
        OUTPUT_PDF,
        pagesize=A4,
        leftMargin=72,
        rightMargin=72,
        topMargin=72,
        bottomMargin=72
    )
    
    # Styles
    base_styles = getSampleStyleSheet()
    
    body_style = ParagraphStyle(
        'AcademicBody',
        parent=base_styles['Normal'],
        fontName='Times-Roman',
        fontSize=10,
        leading=14,
        alignment=4, # Justified
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=6
    )
    
    ch_title_style = ParagraphStyle(
        'ChapterTitle',
        parent=base_styles['Normal'],
        fontName='Times-Bold',
        fontSize=16,
        leading=20,
        alignment=1, # Center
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
        alignment=0, # Left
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
        alignment=1, # Center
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
        alignment=0, # Left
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
        alignment=1, # Center
        textColor=colors.white
    )
    
    tbl_cell_style = ParagraphStyle(
        'TblCellStyle',
        parent=base_styles['Normal'],
        fontName='Times-Roman',
        fontSize=7.5,
        leading=10,
        alignment=0, # Left
        textColor=colors.HexColor('#1E293B')
    )
    
    callout_style = ParagraphStyle(
        'CalloutStyle',
        parent=base_styles['Normal'],
        fontName='Times-Italic',
        fontSize=9.5,
        leading=13.5,
        alignment=4, # Justified
        textColor=colors.HexColor('#0F172A')
    )
    
    story = []
    
    # ----------------- COVER PAGE -----------------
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
    story.append(Paragraph("<b>CONTENTS</b>", ch_title_style))
    toc_data = [
        ("List of Figures", "i"),
        ("List of Tables", "ii"),
        ("Nomenclature", "iii"),
        ("Chapter 1  Introduction", "1"),
        ("  1.1 Background", "1"),
        ("  1.2 Motivation", "2"),
        ("  1.3 Problem Statement", "3"),
        ("  1.4 Scope of the Work", "3"),
        ("  1.5 Organisation of the Report", "4"),
        ("  1.6 Summary", "4"),
        ("Chapter 2  Literature Survey", "5"),
        ("  2.1 Overview of Robot Simulation and Component Selection", "5"),
        ("  2.2 Evolution of Robot Simulation & Design Frameworks", "5"),
        ("  2.3 Comparative Analysis of Existing Work", "7"),
        ("  2.4 Machine Learning and Real-Time Physics in Robotics", "8"),
        ("  2.5 Research Gaps", "9"),
        ("  2.6 Objectives of the Project", "9"),
        ("  2.7 Summary", "10"),
        ("Chapter 3  Software Project Management Plan", "11"),
        ("  3.1 Introduction", "11"),
        ("  3.2 Project Organisation", "11"),
        ("  3.3 Managerial Process", "12"),
        ("  3.4 Technical Process", "12"),
        ("  3.5 Work Packages and Schedule", "13"),
        ("  3.6 Resource Requirements", "14"),
        ("  3.7 Risk Management", "15"),
        ("  3.8 Quality and Configuration Management", "16"),
        ("  3.9 Summary", "16"),
        ("Chapter 4  Software Requirement Specification", "17"),
        ("  4.1 Introduction", "17"),
        ("  4.2 Overall Description", "17"),
        ("  4.3 Specific Requirements", "18"),
        ("  4.4 Use Case Model", "20"),
        ("  4.5 Business Rules and Data Requirements", "21"),
        ("  4.6 Summary", "22"),
        ("Chapter 5  Software Design Document", "23"),
        ("  5.1 Introduction", "23"),
        ("  5.2 Architectural Design", "23"),
        ("  5.3 Detailed Component Design", "25"),
        ("  5.4 Data Design", "30"),
        ("  5.5 User Interface Design", "30"),
        ("  5.6 Design Trade-offs", "31"),
        ("  5.7 Summary", "32"),
        ("Chapter 6  Implementation", "33"),
        ("  6.1 Introduction", "33"),
        ("  6.2 Implementation Environment and Tools", "33"),
        ("  6.3 Component Dataset and Engineering Catalog", "34"),
        ("  6.4 Component Validation Engine (Feature 1)", "35"),
        ("  6.5 Dynamic Block Diagram Generation (Feature 2)", "36"),
        ("  6.6 Datasheet Integration and Verification (Feature 3)", "37"),
        ("  6.7 Environment Management and Kinematic Modeling", "37"),
        ("  6.8 Webots 3D Simulation & Independent Coordinates (Feature 4)", "38"),
        ("  6.9 Machine Learning Model Selection & Prediction (Feature 5)", "39"),
        ("  6.10 2-Environment × 3-Budget Automated Pipeline (Feature 6)", "40"),
        ("  6.11 Algorithms and Pseudo Code", "41"),
        ("  6.12 Summary", "45"),
        ("Chapter 7  Software Test Document", "46"),
        ("  7.1 Introduction", "46"),
        ("  7.2 Test Plan", "46"),
        ("  7.3 Test Cases", "47"),
        ("  7.4 Requirement Traceability", "49"),
        ("  7.5 Test Results and Defects", "50"),
        ("  7.6 Summary", "51"),
        ("Chapter 8  Result and Discussion", "52"),
        ("  8.1 Experimental Setup", "52"),
        ("  8.2 Evaluation Metrics", "52"),
        ("  8.3 Component Selection and BOM Generation Results", "53"),
        ("  8.4 Validation Engine and Rule-Checking Evaluation", "54"),
        ("  8.5 Dynamic Block Diagram & Datasheet Usability Results", "54"),
        ("  8.6 Webots 3D Simulation & Dual-Robot Trajectory Results", "55"),
        ("  8.7 ML Model Evaluation & Regression Comparison", "56"),
        ("  8.8 Automated 6-Scenario Pipeline (2x3 Matrix) Results", "57"),
        ("  8.9 Discussion and Challenges", "58"),
        ("  8.10 Summary", "59"),
        ("Chapter 9  Conclusion and Future Work", "60"),
        ("  9.1 Conclusion", "60"),
        ("  9.2 Future Scope", "61"),
        ("  9.3 Summary", "62"),
        ("References", "63"),
        ("Appendix A  Validation Rules and BOM JSON Schema", "65"),
        ("Appendix B  Component Inventory and Datasheet Catalog", "67")
    ]
    for title, pno in toc_data:
        dots = " ." * int((80 - len(title) - len(pno)) / 2)
        weight = "<b>" if title.startswith("Chapter") or title in ["List of Figures", "List of Tables", "Nomenclature", "References", "Appendix A", "Appendix B"] else ""
        end_weight = "</b>" if weight else ""
        story.append(Paragraph(f"{weight}{title} {dots} {pno}{end_weight}", ParagraphStyle('TOCItem', parent=body_style, fontSize=8.5, leading=11)))
    story.append(PageBreak())
    
    # ----------------- NOMENCLATURE -----------------
    story.append(Paragraph("<b>NOMENCLATURE</b>", ch_title_style))
    nom_rows = [[Paragraph("<b>Abbreviation</b>", tbl_header_style), Paragraph("<b>Full Form</b>", tbl_header_style)]]
    for abbr, full in NOMENCLATURE:
        nom_rows.append([Paragraph(f"<b>{abbr}</b>", tbl_cell_style), Paragraph(full, tbl_cell_style)])
    nom_tbl = Table(nom_rows, colWidths=[120, 330])
    nom_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0F172A')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor('#FFFFFF'), colors.HexColor('#F8FAFC')]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(nom_tbl)
    story.append(PageBreak())
    
    # ----------------- CHAPTERS BUILDER -----------------
    chapters = [
        (CHAPTER_1_TEXT, [], []),
        (CHAPTER_2_TEXT, 
         [("fig_2_1_generations.png", "Fig. 2.1  Three generations of robot simulation and design frameworks"),
          ("fig_2_2_metrics.png", "Fig. 2.2  Headline metrics reported by selected studies and RoboSim")],
         [TABLES_DATA["T2_1"]]),
        (CHAPTER_3_TEXT,
         [("fig_3_1_gantt_phase1.png", "Fig. 3.1  Implementation schedule: planning and module development (Gantt chart)"),
          ("fig_3_2_gantt_phase2.png", "Fig. 3.2  Implementation schedule: testing, simulation and documentation (Gantt chart)")],
         [TABLES_DATA["T3_1"], TABLES_DATA["T3_2"], TABLES_DATA["T3_3"], TABLES_DATA["T3_4"], TABLES_DATA["T3_5"]]),
        (CHAPTER_4_TEXT,
         [("fig_4_1_use_case.png", "Fig. 4.1  Use case diagram of the RoboSim system")],
         [TABLES_DATA["T4_1"], TABLES_DATA["T4_2"], TABLES_DATA["T4_3"]]),
        (CHAPTER_5_TEXT,
         [("fig_5_1_layered_arch.png", "Fig. 5.1  Layered architecture of the RoboSim platform"),
          ("fig_5_2_pipeline_arch.png", "Fig. 5.2  RoboSim 6-stage intelligent processing architecture"),
          ("fig_5_3_erd.png", "Fig. 5.3  Entity-relationship diagram of RoboSim data architecture"),
          ("fig_5_4_dfd_level0.png", "Fig. 5.4  Data flow diagram, level 0 (context diagram)"),
          ("fig_5_5_dfd_level1.png", "Fig. 5.5  Data flow diagram, level 1"),
          ("fig_5_6_class_diagram.png", "Fig. 5.6  Class diagram of the main RoboSim modules"),
          ("fig_5_7_sequence_diagram.png", "Fig. 5.7  Sequence diagram of budget recommendation and simulation execution"),
          ("fig_5_8_flowchart.png", "Fig. 5.8  Flowchart of the end-to-end RoboSim execution workflow")],
         [TABLES_DATA["T5_1"], TABLES_DATA["T5_2"]]),
        (CHAPTER_6_TEXT,
         [("fig_6_2_block_diagram.png", "Fig. 6.2  Dynamic hardware architecture block diagram synthesized by RoboSim"),
          ("fig_6_1_webots_ui.png", "Fig. 6.1  Webots 3D simulation with independent Start/Goal coordinates for Robot 1 and Robot 2"),
          ("fig_6_3_ml_dashboard.png", "Fig. 6.3  Machine Learning Model Selection and Prediction Engine architecture")],
         [TABLES_DATA["T6_1"]]),
        (CHAPTER_7_TEXT, [], [TABLES_DATA["T7_1"], TABLES_DATA["T7_2"]]),
        (CHAPTER_8_TEXT,
         [("fig_8_1_ml_comparison.png", "Fig. 8.1  Machine learning model performance comparison across regression metrics"),
          ("fig_8_2_scenario_comparison.png", "Fig. 8.2  Benchmark results across the 2-Environment × 3-Budget automated pipeline")],
         [TABLES_DATA["T8_1"], TABLES_DATA["T8_4"], TABLES_DATA["T8_2"], TABLES_DATA["T8_3"]]),
        (CHAPTER_9_TEXT, [], [])
    ]
    
    for ch_data, fig_list, tbl_list in chapters:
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
        for s_title, s_content in ch_data["sections"]:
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
                    
        # Tables
        for tdata in tbl_list:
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
        for img_name, fig_cap in fig_list:
            img_path = os.path.join(ASSETS_DIR, img_name)
            if os.path.exists(img_path):
                story.append(Image(img_path, width=5.8*inch, height=2.8*inch))
                story.append(Paragraph(f"<i>{fig_cap}</i>", caption_style))
                story.append(Spacer(1, 6))
                
        story.append(PageBreak())
        
    # ----------------- REFERENCES -----------------
    story.append(Paragraph("<b>REFERENCES</b>", ch_title_style))
    for ref_entry in REFERENCES_LIST:
        story.append(Paragraph(ref_entry, ParagraphStyle('Ref', parent=body_style, fontSize=8.5, leading=12)))
    story.append(PageBreak())
    
    # ----------------- APPENDICES -----------------
    story.append(Paragraph("<b>APPENDIX A: VALIDATION RULES & BOM SCHEMA</b>", ch_title_style))
    for para in APPENDIX_A_TEXT.split("\n\n"):
        if para.strip().startswith("{"):
            story.append(Preformatted(para.strip(), ParagraphStyle('JSON', fontName='Courier', fontSize=7, leading=9)))
        else:
            story.append(Paragraph(para.strip(), body_style))
            
    story.append(Spacer(1, 10))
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
    
    story.append(Paragraph("<b>APPENDIX B: COMPONENT INVENTORY & DATASHEETS</b>", ch_title_style))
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
    
    # Build Document
    doc.build(story, canvasmaker=AcademicNumberedCanvas)
    print(f"RoboSim Major Project Report PDF saved successfully: {OUTPUT_PDF}")

if __name__ == "__main__":
    build_pdf_document()
