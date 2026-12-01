# -*- coding: utf-8 -*-
"""
RoboSim Major Project Report - DOCX Generator
Builds the complete academic report matching Group 9 format using python-docx.
"""

import os
import json
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from report_data import PROJECT_INFO, NOMENCLATURE, TABLES_DATA
from report_text import (
    ABSTRACT_TEXT, CHAPTER_1_TEXT, CHAPTER_2_TEXT, CHAPTER_3_TEXT,
    CHAPTER_4_TEXT, CHAPTER_5_TEXT, CHAPTER_6_TEXT, CHAPTER_7_TEXT,
    CHAPTER_8_TEXT, CHAPTER_9_TEXT, REFERENCES_LIST, APPENDIX_A_TEXT
)

ASSETS_DIR = r"C:\Users\REHAN CHOUDHARY\.gemini\antigravity\scratch\robots\report\assets"
OUTPUT_DOCX = r"C:\Users\REHAN CHOUDHARY\.gemini\antigravity\scratch\robots\report\RoboSim_Major_Project_Report.docx"
TARGETS_JSON = r"C:\Users\REHAN CHOUDHARY\.gemini\antigravity\scratch\robots\report\page_targets.json"

PAGE_TARGETS = {}
if os.path.exists(TARGETS_JSON):
    with open(TARGETS_JSON, "r") as f:
        PAGE_TARGETS = json.load(f)

def get_pg(key, default=1):
    raw = PAGE_TARGETS.get(key, default)
    if isinstance(raw, str):
        try:
            raw = int(raw)
        except ValueError:
            return raw
    ch1_start = PAGE_TARGETS.get("ch1_start", 11)
    if raw < ch1_start:
        roman_numerals = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix"]
        idx = raw - 2
        return roman_numerals[idx] if 0 <= idx < len(roman_numerals) else str(raw)
    return str(raw - ch1_start + 1)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_cell_shading(cell, color_hex):
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shd)

def set_table_borders(table, color="CCCCCC", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def add_header_footer(doc):
    for s in doc.sections:
        s.different_first_page_header_footer = True
        
        # Header
        hdr = s.header
        hp = hdr.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("Somaiya Vidyavihar University  |  K. J. Somaiya School of Engineering  |  RoboSim")
        hrun.font.name = "Times New Roman"
        hrun.font.size = Pt(8.5)
        hrun.font.color.rgb = RGBColor(100, 116, 139)
        
        # Footer
        ftr = s.footer
        fp = ftr.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        frun = fp.add_run("Department of Artificial Intelligence and Data Science  —  Major Project Report")
        frun.font.name = "Times New Roman"
        frun.font.size = Pt(9)
        frun.font.color.rgb = RGBColor(100, 116, 139)

def format_paragraph(p, space_before=0, space_after=6, line_spacing=1.15, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    p.alignment = align

def add_callout_box(doc, text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = tbl.cell(0, 0)
    set_cell_shading(c, "F0F9FF")
    set_cell_margins(c, top=140, bottom=140, left=200, right=200)
    
    # Left border only (accent cyan/blue)
    tcPr = c._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="none"/>'
        f'  <w:left w:val="single" w:sz="24" w:space="0" w:color="0284C7"/>'
        f'  <w:bottom w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)
    
    p = c.paragraphs[0]
    format_paragraph(p, space_before=2, space_after=2, line_spacing=1.15, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(10.5)
    r.font.italic = True
    r.font.color.rgb = RGBColor(15, 23, 42)
    doc.add_paragraph() # spacing

def add_academic_table(doc, tdata):
    # Caption above
    cp = doc.add_paragraph()
    format_paragraph(cp, space_before=10, space_after=4, align=WD_ALIGN_PARAGRAPH.LEFT)
    crun = cp.add_run(tdata["title"])
    crun.font.name = "Times New Roman"
    crun.font.size = Pt(10)
    crun.font.bold = True
    crun.font.color.rgb = RGBColor(15, 23, 42)
    
    headers = tdata["headers"]
    rows = tdata["rows"]
    
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="94A3B8", sz="6")
    
    # Header Row
    for idx, h in enumerate(headers):
        cell = tbl.cell(0, idx)
        set_cell_shading(cell, "0F172A")
        set_cell_margins(cell, top=120, bottom=120, left=140, right=140)
        p = cell.paragraphs[0]
        format_paragraph(p, space_before=0, space_after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
        r = p.add_run(h)
        r.font.name = "Times New Roman"
        r.font.size = Pt(9)
        r.font.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)
        
    # Data Rows
    for r_idx, row in enumerate(rows):
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c_idx)
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=90, bottom=90, left=120, right=120)
            p = cell.paragraphs[0]
            format_paragraph(p, space_before=0, space_after=0, align=WD_ALIGN_PARAGRAPH.LEFT if c_idx > 0 else WD_ALIGN_PARAGRAPH.CENTER)
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(8.5)
            r.font.color.rgb = RGBColor(30, 41, 59)
            
    doc.add_paragraph() # spacing

def add_academic_figure(doc, img_name, caption_text, width_inches=5.8):
    img_path = os.path.join(ASSETS_DIR, img_name)
    if os.path.exists(img_path):
        ip = doc.add_paragraph()
        format_paragraph(ip, space_before=12, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
        irun = ip.add_run()
        irun.add_picture(img_path, width=Inches(width_inches))
        
        # Caption below
        cp = doc.add_paragraph()
        format_paragraph(cp, space_before=2, space_after=12, align=WD_ALIGN_PARAGRAPH.CENTER)
        crun = cp.add_run(caption_text)
        crun.font.name = "Times New Roman"
        crun.font.size = Pt(10)
        crun.font.italic = True
        crun.font.color.rgb = RGBColor(30, 41, 59)

def add_algorithm_box(doc, algo_text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = tbl.cell(0, 0)
    set_cell_shading(c, "F8FAFC")
    set_cell_margins(c, top=120, bottom=120, left=180, right=180)
    
    tcPr = c._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
        f'  <w:left w:val="single" w:sz="16" w:space="0" w:color="2563EB"/>'
        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
        f'  <w:right w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)
    
    p = c.paragraphs[0]
    format_paragraph(p, space_before=2, space_after=2, line_spacing=1.05, align=WD_ALIGN_PARAGRAPH.LEFT)
    r = p.add_run(algo_text)
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(15, 23, 42)
    doc.add_paragraph()

def build_document():
    print("Building RoboSim Major Project Report DOCX...")
    doc = docx.Document()
    
    # Page Setup: A4, 1-inch margins
    for s in doc.sections:
        s.page_width = Inches(8.27)
        s.page_height = Inches(11.69)
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)
        
    add_header_footer(doc)
    
    # ----------------- COVER PAGE -----------------
    p = doc.add_paragraph()
    format_paragraph(p, space_before=10, space_after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run("SOMAIYA VIDYAVIHAR UNIVERSITY\n")
    r.font.name = "Times New Roman"
    r.font.size = Pt(15)
    r.font.bold = True
    r.font.color.rgb = RGBColor(15, 23, 42)
    
    r2 = p.add_run("K. J. SOMAIYA SCHOOL OF ENGINEERING, MUMBAI\n")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(13)
    r2.font.bold = True
    r2.font.color.rgb = RGBColor(30, 41, 59)
    
    r3 = p.add_run("DEPARTMENT OF ARTIFICIAL INTELLIGENCE AND DATA SCIENCE\n\n")
    r3.font.name = "Times New Roman"
    r3.font.size = Pt(12)
    r3.font.bold = True
    r3.font.color.rgb = RGBColor(71, 85, 105)
    
    # Logo
    logo_path = os.path.join(ASSETS_DIR, "somaiya_logo.jpeg")
    if os.path.exists(logo_path):
        lp = doc.add_paragraph()
        format_paragraph(lp, space_before=6, space_after=14, align=WD_ALIGN_PARAGRAPH.CENTER)
        lp.add_run().add_picture(logo_path, width=Inches(1.8))
        
    # Project Title
    tp = doc.add_paragraph()
    format_paragraph(tp, space_before=10, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
    trun = tp.add_run("A MAJOR PROJECT REPORT ON\n")
    trun.font.name = "Times New Roman"
    trun.font.size = Pt(12)
    trun.font.bold = True
    
    trun2 = tp.add_run(PROJECT_INFO["title"].upper() + "\n\n")
    trun2.font.name = "Times New Roman"
    trun2.font.size = Pt(16)
    trun2.font.bold = True
    trun2.font.color.rgb = RGBColor(2, 132, 199)
    
    trun3 = tp.add_run(
        "Submitted in partial fulfilment of the requirements for the degree of\n"
        f"{PROJECT_INFO['degree']}\n\n"
        "Submitted by\n"
    )
    trun3.font.name = "Times New Roman"
    trun3.font.size = Pt(11)
    
    # Students
    sp = doc.add_paragraph()
    format_paragraph(sp, space_before=4, space_after=16, align=WD_ALIGN_PARAGRAPH.CENTER)
    for stu in PROJECT_INFO["students"]:
        srun = sp.add_run(f"{stu['name']}  (Roll No. {stu['roll']})\n")
        srun.font.name = "Times New Roman"
        srun.font.size = Pt(11.5)
        srun.font.bold = True
        
    # Guide & Academic Year
    gp = doc.add_paragraph()
    format_paragraph(gp, space_before=10, space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
    grun = gp.add_run(
        f"Project Group: {PROJECT_INFO['group_id']}\n\n"
        f"Under the Guidance of\n"
        f"{PROJECT_INFO['guide']}\n"
        "Assistant Professor, Department of AI & Data Science\n\n"
        f"Academic Year: {PROJECT_INFO['academic_year']}"
    )
    grun.font.name = "Times New Roman"
    grun.font.size = Pt(11)
    
    doc.add_page_break()
    
    # ----------------- CERTIFICATE -----------------
    cp = doc.add_paragraph()
    format_paragraph(cp, space_before=10, space_after=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    crun = cp.add_run("CERTIFICATE")
    crun.font.name = "Times New Roman"
    crun.font.size = Pt(16)
    crun.font.bold = True
    
    cbody = doc.add_paragraph()
    format_paragraph(cbody, space_before=10, space_after=12, line_spacing=1.3, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    cbody_run = cbody.add_run(
        f"This is to certify that the project entitled \"{PROJECT_INFO['title']}\" is a bonafide record of the "
        f"work carried out by {PROJECT_INFO['students'][0]['name']} (Roll No. {PROJECT_INFO['students'][0]['roll']}) "
        f"and {PROJECT_INFO['students'][1]['name']} (Roll No. {PROJECT_INFO['students'][1]['roll']}) under my guidance "
        f"and supervision, in partial fulfilment of the requirements for the award of the degree of {PROJECT_INFO['degree']} "
        f"of {PROJECT_INFO['university']} during the academic year {PROJECT_INFO['academic_year']}."
    )
    cbody_run.font.name = "Times New Roman"
    cbody_run.font.size = Pt(12)
    
    # Signature Table
    doc.add_paragraph() # space
    sig_tbl = doc.add_table(rows=2, cols=2)
    sig_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    sig_data = [
        [f"______________________\n{PROJECT_INFO['guide']}\nProject Guide", 
         f"______________________\n{PROJECT_INFO['hod']}\nHead of Department"],
        [f"\n______________________\nInternal Examiner", 
         f"\n______________________\nExternal Examiner"]
    ]
    for r_i, row in enumerate(sig_data):
        for c_i, val in enumerate(row):
            cell = sig_tbl.cell(r_i, c_i)
            p = cell.paragraphs[0]
            format_paragraph(p, space_before=10, space_after=10, align=WD_ALIGN_PARAGRAPH.CENTER)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(10.5)
            r.font.bold = True
            
    doc.add_page_break()
    
    # ----------------- DECLARATION -----------------
    dp = doc.add_paragraph()
    format_paragraph(dp, space_before=10, space_after=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    drun = dp.add_run("DECLARATION")
    drun.font.name = "Times New Roman"
    drun.font.size = Pt(16)
    drun.font.bold = True
    
    dbody = doc.add_paragraph()
    format_paragraph(dbody, space_before=10, space_after=20, line_spacing=1.3, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    dbody_run = dbody.add_run(
        "We declare that this written submission represents our own ideas in our own words and, where the ideas "
        "or words of others have been included, we have adequately cited and referenced the original sources. "
        "We also declare that we have adhered to all principles of academic honesty and integrity and have not "
        "misrepresented, fabricated or falsified any idea, data, fact or source in our submission. We understand "
        "that any violation of the above will be cause for disciplinary action by the Institute and can also "
        "evoke penal action from the sources which have thus not been properly cited or from whom proper permission "
        "has not been taken when needed.\n\n"
        "Place: Mumbai\n"
        "Date: November 2026"
    )
    dbody_run.font.name = "Times New Roman"
    dbody_run.font.size = Pt(12)
    
    # Student sign table
    st_tbl = doc.add_table(rows=1, cols=2)
    st_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, stu in enumerate(PROJECT_INFO["students"]):
        cell = st_tbl.cell(0, idx)
        p = cell.paragraphs[0]
        format_paragraph(p, space_before=20, space_after=6, align=WD_ALIGN_PARAGRAPH.CENTER)
        r = p.add_run(f"______________________\n{stu['name']}\n(Roll No. {stu['roll']})")
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)
        r.font.bold = True
        
    doc.add_page_break()
    
    # ----------------- ABSTRACT & KEYWORDS -----------------
    ab_p = doc.add_paragraph()
    format_paragraph(ab_p, space_before=10, space_after=12, align=WD_ALIGN_PARAGRAPH.CENTER)
    ab_run = ab_p.add_run("ABSTRACT")
    ab_run.font.name = "Times New Roman"
    ab_run.font.size = Pt(16)
    ab_run.font.bold = True
    
    ab_body = doc.add_paragraph()
    format_paragraph(ab_body, space_before=6, space_after=14, line_spacing=1.2, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    arun = ab_body.add_run(ABSTRACT_TEXT)
    arun.font.name = "Times New Roman"
    arun.font.size = Pt(11.5)
    
    kw_p = doc.add_paragraph()
    format_paragraph(kw_p, space_before=10, space_after=6, align=WD_ALIGN_PARAGRAPH.LEFT)
    kw_run1 = kw_p.add_run("Keywords: ")
    kw_run1.font.name = "Times New Roman"
    kw_run1.font.size = Pt(11)
    kw_run1.font.bold = True
    
    kw_run2 = kw_p.add_run(
        "Autonomous Mobile Robots (AMRs), Budget-Constrained Optimization, Multi-Rule Compatibility Validation, "
        "Webots 3D Physics Simulation, Greedy Knapsack Heuristics, Dynamic Hardware Schematics, Machine Learning "
        "Performance Prediction, Bill of Materials (BOM)."
    )
    kw_run2.font.name = "Times New Roman"
    kw_run2.font.size = Pt(11)
    kw_run2.font.italic = True
    
    doc.add_page_break()
    
    # ----------------- TABLE OF CONTENTS -----------------
    toc_p = doc.add_paragraph()
    format_paragraph(toc_p, space_before=10, space_after=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    trun = toc_p.add_run("CONTENTS")
    trun.font.name = "Times New Roman"
    trun.font.size = Pt(16)
    trun.font.bold = True
    
    toc_entries = [
        ("List of Figures", get_pg("figures_page", "vi")),
        ("List of Tables", get_pg("tables_page", "vii")),
        ("Nomenclature", get_pg("nomen_page", "viii")),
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
        ("  6.8 Webots 3D Simulation & Independent Coordinate Selection (Feature 4)", get_pg("sec_6_8", "38")),
        ("  6.9 Machine Learning Model Selection and Prediction Engine (Feature 5)", get_pg("sec_6_9", "39")),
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
        ("  8.5 Dynamic Block Diagram and Datasheet Usability Results", get_pg("sec_8_5", "54")),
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
        ("Appendix A  Engineering Validation Rules and BOM JSON Schema", get_pg("app_a_start", "65")),
        ("Appendix B  Component Inventory and Datasheet Catalog", get_pg("app_b_start", "67")),
        ("Appendix C  6-Scenario Benchmark Evaluation Matrix", get_pg("app_b_start", "69"))
    ]
    
    for title, pno in toc_entries:
        tp = doc.add_paragraph()
        format_paragraph(tp, space_before=1, space_after=1, align=WD_ALIGN_PARAGRAPH.LEFT)
        dots = " ." * int((75 - len(title) - len(pno)) / 2)
        r = tp.add_run(f"{title} {dots} {pno}")
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        if title.startswith("Chapter") or title in ["List of Figures", "List of Tables", "Nomenclature", "References", "Appendix A", "Appendix B", "Appendix C"]:
            r.font.bold = True
            
    doc.add_page_break()
    
    # ----------------- LIST OF FIGURES -----------------
    lf_p = doc.add_paragraph()
    format_paragraph(lf_p, space_before=10, space_after=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    lfrun = lf_p.add_run("LIST OF FIGURES")
    lfrun.font.name = "Times New Roman"
    lfrun.font.size = Pt(16)
    lfrun.font.bold = True
    
    figures_list = [
        ("Fig. 2.1  Three generations of robot simulation and design frameworks", get_pg("fig_2_1", "6")),
        ("Fig. 2.2  Headline metrics reported by selected studies and RoboSim", get_pg("fig_2_2", "7")),
        ("Fig. 3.1  Implementation schedule: planning and module development (Gantt chart)", get_pg("fig_3_1", "12")),
        ("Fig. 3.2  Implementation schedule: testing, simulation and documentation (Gantt chart)", get_pg("fig_3_2", "12")),
        ("Fig. 4.1  Use case diagram of the RoboSim system", get_pg("fig_4_1", "18")),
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
    
    for title, pno in figures_list:
        fp = doc.add_paragraph()
        format_paragraph(fp, space_before=2, space_after=2, align=WD_ALIGN_PARAGRAPH.LEFT)
        dots = " ." * int((75 - len(title) - len(pno)) / 2)
        r = fp.add_run(f"{title} {dots} {pno}")
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        
    doc.add_page_break()
    
    # ----------------- LIST OF TABLES -----------------
    lt_p = doc.add_paragraph()
    format_paragraph(lt_p, space_before=10, space_after=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    ltrun = lt_p.add_run("LIST OF TABLES")
    ltrun.font.name = "Times New Roman"
    ltrun.font.size = Pt(16)
    ltrun.font.bold = True
    
    tables_list = [
        ("TABLE 2.1  Comparison of the surveyed primary studies with RoboSim", get_pg("tbl_2_1", "6")),
        ("TABLE 3.1  Project team and functional responsibilities", get_pg("tbl_3_1", "9")),
        ("TABLE 3.2  Technologies planned and implemented across the engineering stack", get_pg("tbl_3_2", "10")),
        ("TABLE 3.3  Work packages, schedule allocation, and deliverable status", get_pg("tbl_3_3", "10")),
        ("TABLE 3.4  Hardware and software resources utilized in development", get_pg("tbl_3_4", "11")),
        ("TABLE 3.5  Software engineering risk register and mitigation protocols", get_pg("tbl_3_5", "11")),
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
    
    for title, pno in tables_list:
        tp = doc.add_paragraph()
        format_paragraph(tp, space_before=2, space_after=2, align=WD_ALIGN_PARAGRAPH.LEFT)
        dots = " ." * int((75 - len(title) - len(pno)) / 2)
        r = tp.add_run(f"{title} {dots} {pno}")
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        
    doc.add_page_break()
    
    # ----------------- NOMENCLATURE -----------------
    np_p = doc.add_paragraph()
    format_paragraph(np_p, space_before=10, space_after=14, align=WD_ALIGN_PARAGRAPH.CENTER)
    nprun = np_p.add_run("NOMENCLATURE")
    nprun.font.name = "Times New Roman"
    nprun.font.size = Pt(16)
    nprun.font.bold = True
    
    ntbl = doc.add_table(rows=len(NOMENCLATURE) + 1, cols=2)
    ntbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(ntbl, color="94A3B8", sz="6")
    
    # Header
    for idx, h in enumerate(["Abbreviation", "Full Form"]):
        c = ntbl.cell(0, idx)
        set_cell_shading(c, "0F172A")
        set_cell_margins(c, top=100, bottom=100, left=140, right=140)
        p = c.paragraphs[0]
        format_paragraph(p, space_before=0, space_after=0, align=WD_ALIGN_PARAGRAPH.CENTER if idx == 0 else WD_ALIGN_PARAGRAPH.LEFT)
        r = p.add_run(h)
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.5)
        r.font.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)
        
    for r_i, (abbr, full) in enumerate(NOMENCLATURE):
        bg = "F8FAFC" if r_i % 2 == 1 else "FFFFFF"
        for c_i, val in enumerate([abbr, full]):
            c = ntbl.cell(r_i + 1, c_i)
            set_cell_shading(c, bg)
            set_cell_margins(c, top=80, bottom=80, left=120, right=120)
            p = c.paragraphs[0]
            format_paragraph(p, space_before=0, space_after=0, align=WD_ALIGN_PARAGRAPH.CENTER if c_i == 0 else WD_ALIGN_PARAGRAPH.LEFT)
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(9)
            if c_i == 0:
                r.font.bold = True
            r.font.color.rgb = RGBColor(30, 41, 59)
            
    doc.add_page_break()
    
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
        # Chapter Heading
        ch_p = doc.add_paragraph()
        format_paragraph(ch_p, space_before=16, space_after=10, align=WD_ALIGN_PARAGRAPH.CENTER)
        ch_run = ch_p.add_run(ch_data["title"])
        ch_run.font.name = "Times New Roman"
        ch_run.font.size = Pt(18)
        ch_run.font.bold = True
        ch_run.font.color.rgb = RGBColor(15, 23, 42)
        
        # Callout summary box
        add_callout_box(doc, ch_data["callout"])
        
        # Sections
        sec_idx = 0
        for s_title, s_content in ch_data["sections"]:
            sp = doc.add_paragraph()
            format_paragraph(sp, space_before=12, space_after=4, align=WD_ALIGN_PARAGRAPH.LEFT)
            srun = sp.add_run(s_title)
            srun.font.name = "Times New Roman"
            srun.font.size = Pt(13.5)
            srun.font.bold = True
            srun.font.color.rgb = RGBColor(30, 41, 59)
            
            # Content Paragraphs
            for para in s_content.split("\n\n"):
                if para.strip().startswith("----------------------------------------------------------------------------------------------------"):
                    add_algorithm_box(doc, para.strip())
                else:
                    cp = doc.add_paragraph()
                    format_paragraph(cp, space_before=2, space_after=6, line_spacing=1.15, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
                    crun = cp.add_run(para.strip())
                    crun.font.name = "Times New Roman"
                    crun.font.size = Pt(11.5)
                    crun.font.color.rgb = RGBColor(15, 23, 42)
                    
            sec_idx += 1
            
        # Add Chapter Tables
        for tdata in tbl_list:
            add_academic_table(doc, tdata)
            
        # Add Chapter Figures
        for img_name, fig_cap in fig_list:
            add_academic_figure(doc, img_name, fig_cap)
            
        doc.add_page_break()
        
    # ----------------- REFERENCES -----------------
    ref_p = doc.add_paragraph()
    format_paragraph(ref_p, space_before=14, space_after=12, align=WD_ALIGN_PARAGRAPH.CENTER)
    ref_run = ref_p.add_run("REFERENCES")
    ref_run.font.name = "Times New Roman"
    ref_run.font.size = Pt(16)
    ref_run.font.bold = True
    
    for ref_entry in REFERENCES_LIST:
        rp = doc.add_paragraph()
        format_paragraph(rp, space_before=2, space_after=4, line_spacing=1.15, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        r = rp.add_run(ref_entry)
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(15, 23, 42)
        
    doc.add_page_break()
    
    # ----------------- APPENDICES -----------------
    app_p = doc.add_paragraph()
    format_paragraph(app_p, space_before=14, space_after=10, align=WD_ALIGN_PARAGRAPH.CENTER)
    app_run = app_p.add_run("APPENDIX A: VALIDATION RULES & BOM JSON SCHEMA")
    app_run.font.name = "Times New Roman"
    app_run.font.size = Pt(15)
    app_run.font.bold = True
    
    for para in APPENDIX_A_TEXT.split("\n\n"):
        if para.strip().startswith("{"):
            add_algorithm_box(doc, para.strip())
        else:
            p = doc.add_paragraph()
            format_paragraph(p, space_before=2, space_after=4, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
            r = p.add_run(para.strip())
            r.font.name = "Times New Roman"
            r.font.size = Pt(11)
            
    add_academic_table(doc, TABLES_DATA["TA_1"])
    doc.add_page_break()
    
    app_b_p = doc.add_paragraph()
    format_paragraph(app_b_p, space_before=14, space_after=10, align=WD_ALIGN_PARAGRAPH.CENTER)
    app_b_run = app_b_p.add_run("APPENDIX B: COMPONENT INVENTORY & DATASHEETS")
    app_b_run.font.name = "Times New Roman"
    app_b_run.font.size = Pt(15)
    app_b_run.font.bold = True
    
    add_academic_table(doc, TABLES_DATA["TB_1"])
    
    doc.save(OUTPUT_DOCX)
    print(f"RoboSim Major Project Report DOCX saved successfully: {OUTPUT_DOCX}")

if __name__ == "__main__":
    build_document()
