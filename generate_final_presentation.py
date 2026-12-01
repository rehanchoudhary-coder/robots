import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    blank_layout = prs.slide_layouts[6]

    # Common Assets
    logo_somaiya = "extracted_pdf_assets/p1_img0_Image1.jpg"
    logo_trust = "extracted_pdf_assets/p1_img1_Image2.jpg"
    wf_img = "extracted_pdf_assets/p4_img2_Image3.jpg"
    stage12_img = "extracted_pdf_assets/p5_img4_Image5.jpg"
    stage34_img = "extracted_pdf_assets/p6_img4_Image5.jpg"
    arch_img = "extracted_pdf_assets/p7_img5_Image6.jpg"

    # Color Palette
    DARK_NAVY = RGBColor(0x16, 0x1E, 0x2A)
    ACCENT_BLUE = RGBColor(0x11, 0x69, 0xDC)
    EMERALD_GREEN = RGBColor(0x10, 0xB9, 0x81)
    CYAN_TEAL = RGBColor(0x0E, 0xA5, 0xE9)
    TEXT_DARK = RGBColor(0x1E, 0x29, 0x3B)
    TEXT_MUTED = RGBColor(0x64, 0x74, 0x8B)
    CARD_BG = RGBColor(0xF8, 0xFA, 0xFC)
    BORDER_COLOR = RGBColor(0xE2, 0xE8, 0xF0)
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)

    def add_header(slide, tag_text, title_text):
        # Logos
        if os.path.exists(logo_somaiya):
            slide.shapes.add_picture(logo_somaiya, Inches(0.6), Inches(0.32), width=Inches(2.1))
        if os.path.exists(logo_trust):
            slide.shapes.add_picture(logo_trust, Inches(11.8), Inches(0.32), width=Inches(0.95))

        # Pill Tag
        if tag_text:
            tag_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.15), Inches(2.8), Inches(0.32))
            tag_shape.fill.solid()
            tag_shape.fill.fore_color.rgb = RGBColor(0xEE, 0xF2, 0xF6)
            tag_shape.line.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
            tag_shape.line.width = Pt(1)
            tf = tag_shape.text_frame
            tf.word_wrap = False
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            run = p.add_run()
            run.text = tag_text
            run.font.name = "Arial"
            run.font.size = Pt(9.5)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

        # Slide Title
        title_box = slide.shapes.add_textbox(Inches(0.6), Inches(1.5), Inches(12.0), Inches(0.6))
        tf = title_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = title_text
        run.font.name = "Arial"
        run.font.size = Pt(24)
        run.font.bold = True
        run.font.color.rgb = TEXT_DARK

    # ════════════════════════════════════════════════════════════════════════════
    # SLIDE 1: Title Slide
    # ════════════════════════════════════════════════════════════════════════════
    s1 = prs.slides.add_slide(blank_layout)
    if os.path.exists(logo_somaiya):
        s1.shapes.add_picture(logo_somaiya, Inches(0.6), Inches(0.4), width=Inches(2.3))
    if os.path.exists(logo_trust):
        s1.shapes.add_picture(logo_trust, Inches(11.6), Inches(0.4), width=Inches(1.1))

    # Title & Subtitle Box
    t_box = s1.shapes.add_textbox(Inches(0.6), Inches(1.7), Inches(12.0), Inches(1.6))
    tf1 = t_box.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    r1 = p1.add_run()
    r1.text = "Budget-Based Robot Simulator using ML"
    r1.font.name = "Arial"
    r1.font.size = Pt(34)
    r1.font.bold = True
    r1.font.color.rgb = TEXT_DARK

    p1_sub = tf1.add_paragraph()
    p1_sub.alignment = PP_ALIGN.CENTER
    p1_sub.space_before = Pt(12)
    r1_sub = p1_sub.add_run()
    r1_sub.text = "Semester VII B.Tech Major Project | Internal Evaluation – 1"
    r1_sub.font.name = "Arial"
    r1_sub.font.size = Pt(15)
    r1_sub.font.color.rgb = TEXT_MUTED

    # Divider line
    line = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(3.3), Inches(12.133), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0x94, 0xA3, 0xB8)
    line.line.fill.background()

    # Dark metadata card
    c1 = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(3.6), Inches(5.6), Inches(2.8))
    c1.fill.solid()
    c1.fill.fore_color.rgb = DARK_NAVY
    c1.line.color.rgb = RGBColor(0x33, 0x41, 0x55)
    c1.line.width = Pt(1.5)
    tfc1 = c1.text_frame
    tfc1.vertical_anchor = MSO_ANCHOR.TOP
    tfc1.margin_left = Inches(0.4)
    tfc1.margin_top = Inches(0.35)

    pc1_0 = tfc1.paragraphs[0]
    rc1_0 = pc1_0.add_run()
    rc1_0.text = "Group ID: 28\n"
    rc1_0.font.name = "Arial"
    rc1_0.font.size = Pt(18)
    rc1_0.font.bold = True
    rc1_0.font.color.rgb = WHITE

    pc1_1 = tfc1.add_paragraph()
    pc1_1.space_before = Pt(8)
    rc1_1 = pc1_1.add_run()
    rc1_1.text = "Rehan Choudhary\nSwaraj Jagtap\n"
    rc1_1.font.name = "Arial"
    rc1_1.font.size = Pt(15)
    rc1_1.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    pc1_2 = tfc1.add_paragraph()
    pc1_2.space_before = Pt(14)
    rc1_2 = pc1_2.add_run()
    rc1_2.text = "Guide: Mrs. Kiran Kumari"
    rc1_2.font.name = "Arial"
    rc1_2.font.size = Pt(15)
    rc1_2.font.bold = True
    rc1_2.font.color.rgb = RGBColor(0x38, 0xBD, 0xF8)

    # ════════════════════════════════════════════════════════════════════════════
    # SLIDE 2: Problem Definition & Objective
    # ════════════════════════════════════════════════════════════════════════════
    s2 = prs.slides.add_slide(blank_layout)
    add_header(s2, "PROJECT FOUNDATION", "Problem Definition & Objective")

    # Section Subheader Left
    lbl2_l = s2.shapes.add_textbox(Inches(0.6), Inches(2.2), Inches(6.0), Inches(0.4))
    lbl2_l.text_frame.paragraphs[0].add_run().text = "Problem Definition"
    lbl2_l.text_frame.paragraphs[0].runs[0].font.size = Pt(15)
    lbl2_l.text_frame.paragraphs[0].runs[0].font.bold = True
    lbl2_l.text_frame.paragraphs[0].runs[0].font.color.rgb = TEXT_DARK

    # 3 Cards on Left
    problems = [
        ("Design Complexity", "Designing robots for diverse environments — indoor, outdoor, rough terrain — demands deep expertise in hardware, kinematic, and electronic component selection."),
        ("Cost Constraints", "Limited budgets make it difficult to select components that balance cost, power efficiency, and performance without expert guidance."),
        ("Simulation Gap", "Deploying robots without prior simulation leads to costly failures, safety risks, and inefficient design iterations.")
    ]

    card_y = 2.65
    for title, desc in problems:
        c = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(card_y), Inches(6.0), Inches(1.3))
        c.fill.solid()
        c.fill.fore_color.rgb = WHITE
        c.line.color.rgb = BORDER_COLOR
        c.line.width = Pt(1.5)
        # Left accent stripe
        stripe = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(card_y), Inches(0.12), Inches(1.3))
        stripe.fill.solid()
        stripe.fill.fore_color.rgb = ACCENT_BLUE
        stripe.line.fill.background()

        tfc = c.text_frame
        tfc.margin_left = Inches(0.25)
        tfc.margin_right = Inches(0.2)
        tfc.margin_top = Inches(0.15)
        p = tfc.paragraphs[0]
        r = p.add_run()
        r.text = title
        r.font.name = "Arial"
        r.font.size = Pt(13)
        r.font.bold = True
        r.font.color.rgb = TEXT_DARK

        p_desc = tfc.add_paragraph()
        p_desc.space_before = Pt(4)
        r_desc = p_desc.add_run()
        r_desc.text = desc
        r_desc.font.name = "Arial"
        r_desc.font.size = Pt(10.5)
        r_desc.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

        card_y += 1.45

    # Right: Project Objective Dark Card
    c_obj = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.0), Inches(2.65), Inches(5.7), Inches(4.2))
    c_obj.fill.solid()
    c_obj.fill.fore_color.rgb = DARK_NAVY
    c_obj.line.color.rgb = RGBColor(0x33, 0x41, 0x55)
    c_obj.line.width = Pt(1.5)

    tf_obj = c_obj.text_frame
    tf_obj.margin_left = Inches(0.4)
    tf_obj.margin_top = Inches(0.35)
    tf_obj.margin_right = Inches(0.3)

    po_0 = tf_obj.paragraphs[0]
    ro_0 = po_0.add_run()
    ro_0.text = "Project Objective"
    ro_0.font.name = "Arial"
    ro_0.font.size = Pt(16)
    ro_0.font.bold = True
    ro_0.font.color.rgb = WHITE

    po_1 = tf_obj.add_paragraph()
    po_1.space_before = Pt(10)
    ro_1 = po_1.add_run()
    ro_1.text = "Develop an AI-based robot simulator (Robosim) that provides:"
    ro_1.font.name = "Arial"
    ro_1.font.size = Pt(12)
    ro_1.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    bullets = [
        "Natural-language robot requirement parsing",
        "Budget-aware component recommendations (BOM)",
        "Electrical compatibility & power budget verification",
        "User-configurable robot assembly & modification",
        "Webots 3D virtual environment simulation",
        "Independent multi-robot kinematic navigation",
        "ML-based real-time performance evaluation & rating"
    ]
    for b in bullets:
        pb = tf_obj.add_paragraph()
        pb.space_before = Pt(6)
        rb = pb.add_run()
        rb.text = f"•  {b}"
        rb.font.name = "Arial"
        rb.font.size = Pt(11)
        rb.font.color.rgb = RGBColor(0xF1, 0xF5, 0xF9)

    # ════════════════════════════════════════════════════════════════════════════
    # SLIDE 3: Requirements, Literature Survey & Technologies
    # ════════════════════════════════════════════════════════════════════════════
    s3 = prs.slides.add_slide(blank_layout)
    add_header(s3, "TECHNICAL GROUNDWORK", "Requirements, Literature Survey & Technologies")

    # Left: Requirements
    req_box = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(2.2), Inches(4.8), Inches(4.1))
    req_box.fill.solid()
    req_box.fill.fore_color.rgb = CARD_BG
    req_box.line.color.rgb = BORDER_COLOR
    tf_req = req_box.text_frame
    tf_req.margin_left = Inches(0.3)
    tf_req.margin_top = Inches(0.2)

    p = tf_req.paragraphs[0]
    r = p.add_run()
    r.text = "Functional Requirements"
    r.font.name = "Arial"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = TEXT_DARK

    fn_reqs = [
        "Natural-language robot requirement input",
        "AI-based component recommendation",
        "Component review, voltage & budget validation",
        "Robot configuration & kinematic assembly",
        "Virtual 3D environment simulation",
        "Real-time ML performance evaluation",
        "Interactive analytics & live rating dashboard"
    ]
    for fr in fn_reqs:
        p = tf_req.add_paragraph()
        p.space_before = Pt(3)
        r = p.add_run()
        r.text = f"•  {fr}"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    p_nf = tf_req.add_paragraph()
    p_nf.space_before = Pt(10)
    r_nf = p_nf.add_run()
    r_nf.text = "Non-Functional Requirements"
    r_nf.font.name = "Arial"
    r_nf.font.size = Pt(12)
    r_nf.font.bold = True
    r_nf.font.color.rgb = TEXT_DARK

    p_nf_sub = tf_req.add_paragraph()
    p_nf_sub.space_before = Pt(2)
    r_nf_sub = p_nf_sub.add_run()
    r_nf_sub.text = "•  Accuracy | Responsiveness | Scalability\n•  Usability | Determinism | Maintainability"
    r_nf_sub.font.size = Pt(9.5)
    r_nf_sub.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    # Right: Technologies Grid (6 cards)
    techs = [
        ("Frontend", "Next.js 16 · React · Tailwind CSS"),
        ("AI Layer", "LLM Chatbot · Groq API Explainer"),
        ("ML Backend", "Python · FastAPI · scikit-learn"),
        ("Simulation", "Webots 3D · ODE Physics · Three.js"),
        ("Data", "JSON/CSV Electronics Hardware Catalog"),
        ("Visualization", "Dynamic HUD Telemetry · Chart.js")
    ]
    tx_start = 5.7
    ty_start = 2.2
    for i, (cat, val) in enumerate(techs):
        row = i // 2
        col = i % 2
        bx = tx_start + col * 3.55
        by = ty_start + row * 1.05

        box = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(bx), Inches(by), Inches(3.4), Inches(0.95))
        box.fill.solid()
        box.fill.fore_color.rgb = WHITE
        box.line.color.rgb = BORDER_COLOR
        box.line.width = Pt(1.2)

        tf = box.text_frame
        tf.margin_left = Inches(0.2)
        tf.margin_top = Inches(0.12)
        p0 = tf.paragraphs[0]
        r0 = p0.add_run()
        r0.text = cat
        r0.font.name = "Arial"
        r0.font.size = Pt(10)
        r0.font.bold = True
        r0.font.color.rgb = TEXT_MUTED

        p1 = tf.add_paragraph()
        p1.space_before = Pt(2)
        r1 = p1.add_run()
        r1.text = val
        r1.font.name = "Arial"
        r1.font.size = Pt(11)
        r1.font.bold = True
        r1.font.color.rgb = TEXT_DARK

    # Bottom Callout: Research Gap
    gap_box = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.7), Inches(5.45), Inches(7.0), Inches(0.85))
    gap_box.fill.solid()
    gap_box.fill.fore_color.rgb = RGBColor(0xEE, 0xF2, 0xF6)
    gap_box.line.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    tf_gap = gap_box.text_frame
    tf_gap.margin_left = Inches(0.25)
    tf_gap.margin_top = Inches(0.12)
    p_gap = tf_gap.paragraphs[0]
    r_gap = p_gap.add_run()
    r_gap.text = "Research Gap: Existing work addresses AI-assisted robotics, simulation, and ML control in isolation. This project integrates natural-language input, budget-aware selection, Webots 3D simulation, and real-time ML evaluation into a unified workflow."
    r_gap.font.name = "Arial"
    r_gap.font.size = Pt(10)
    r_gap.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    # ════════════════════════════════════════════════════════════════════════════
    # SLIDE 4: End-to-End System Workflow
    # ════════════════════════════════════════════════════════════════════════════
    s4 = prs.slides.add_slide(blank_layout)
    add_header(s4, "SYSTEM DESIGN", "End-to-End System Workflow")

    # Workflow Diagram
    if os.path.exists(wf_img):
        s4.shapes.add_picture(wf_img, Inches(0.6), Inches(2.2), width=Inches(12.133))

    # Phase 1: Input & Recommendation Phase
    p1_card = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(4.7), Inches(5.9), Inches(2.3))
    p1_card.fill.solid()
    p1_card.fill.fore_color.rgb = CARD_BG
    p1_card.line.color.rgb = BORDER_COLOR
    tf_p1 = p1_card.text_frame
    tf_p1.margin_left = Inches(0.3)
    tf_p1.margin_top = Inches(0.2)
    p = tf_p1.paragraphs[0]
    r = p.add_run()
    r.text = "Input & Recommendation Phase"
    r.font.name = "Arial"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = TEXT_DARK

    p1_bullets = [
        "User describes desired robot using natural language or parameters",
        "Chatbot / optimization engine generates component recommendations",
        "Recommended components automatically transfer to Build section",
        "User reviews and modifies Bill of Materials (BOM) under budget limit"
    ]
    for b in p1_bullets:
        p = tf_p1.add_paragraph()
        p.space_before = Pt(3)
        r = p.add_run()
        r.text = f"•  {b}"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    # Phase 2: Simulation & Evaluation Phase
    p2_card = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(4.7), Inches(5.9), Inches(2.3))
    p2_card.fill.solid()
    p2_card.fill.fore_color.rgb = CARD_BG
    p2_card.line.color.rgb = BORDER_COLOR
    tf_p2 = p2_card.text_frame
    tf_p2.margin_left = Inches(0.3)
    tf_p2.margin_top = Inches(0.2)
    p = tf_p2.paragraphs[0]
    r = p.add_run()
    r.text = "Simulation & Evaluation Phase"
    r.font.name = "Arial"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = TEXT_DARK

    p2_bullets = [
        "After confirmation, robot initializes in Webots 3D virtual environment",
        "Kinematic parameters and sensor configurations loaded into simulation",
        "Real-time simulation state & telemetry streamed continuously",
        "Live dynamic performance rating & metrics presented in dedicated panel"
    ]
    for b in p2_bullets:
        p = tf_p2.add_paragraph()
        p.space_before = Pt(3)
        r = p.add_run()
        r.text = f"•  {b}"
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    # ════════════════════════════════════════════════════════════════════════════
    # SLIDE 5: Implementation – Stage 1 & 2
    # ════════════════════════════════════════════════════════════════════════════
    s5 = prs.slides.add_slide(blank_layout)
    add_header(s5, "IMPLEMENTATION – STAGE 1 & 2", "ChatbotInterface & BuildSection")

    # Left Column: Chatbot & Build Explanations
    c_s1 = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(2.2), Inches(6.4), Inches(2.2))
    c_s1.fill.solid()
    c_s1.fill.fore_color.rgb = WHITE
    c_s1.line.color.rgb = BORDER_COLOR
    tf_s1 = c_s1.text_frame
    tf_s1.margin_left = Inches(0.25)
    tf_s1.margin_top = Inches(0.2)
    p = tf_s1.paragraphs[0]
    r = p.add_run()
    r.text = "ChatbotInterface"
    r.font.name = "Arial"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = TEXT_DARK

    p1 = tf_s1.add_paragraph()
    p1.space_before = Pt(4)
    r1 = p1.add_run()
    r1.text = "User enters a natural-language prompt describing:\n"
    r1.font.size = Pt(10)
    r1.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
    r1_quote = p1.add_run()
    r1_quote.text = '“Design a robot for outdoor surveillance on rough terrain with a limited budget.”\n'
    r1_quote.font.size = Pt(10)
    r1_quote.font.bold = True
    r1_quote.font.color.rgb = ACCENT_BLUE

    p2 = tf_s1.add_paragraph()
    p2.space_before = Pt(3)
    r2 = p2.add_run()
    r2.text = "Chatbot interprets requirements, identifies constraints, recommends components, and displays a transition action: “Go to Build Section”"
    r2.font.size = Pt(10)
    r2.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    # Build Section Box
    c_s2 = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(4.55), Inches(6.4), Inches(2.45))
    c_s2.fill.solid()
    c_s2.fill.fore_color.rgb = CARD_BG
    c_s2.line.color.rgb = BORDER_COLOR
    tf_s2 = c_s2.text_frame
    tf_s2.margin_left = Inches(0.25)
    tf_s2.margin_top = Inches(0.15)
    p = tf_s2.paragraphs[0]
    r = p.add_run()
    r.text = "BuildSection Workflow"
    r.font.name = "Arial"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = TEXT_DARK

    steps = [
        ("1", "Auto-Populated Components", "Recommended components transferred automatically to Bill of Materials."),
        ("2", "Review & Modify", "User reviews component selections and makes adjustments as needed."),
        ("3", "Confirm Configuration", "User confirms final hardware configuration and electrical compatibility."),
        ("4", "Proceed to Simulation", "Transition triggered: “Go to Simulate Section”")
    ]
    for num, stitle, sdesc in steps:
        p = tf_s2.add_paragraph()
        p.space_before = Pt(3)
        rn = p.add_run()
        rn.text = f"{num}.  {stitle}: "
        rn.font.size = Pt(10)
        rn.font.bold = True
        rn.font.color.rgb = TEXT_DARK
        rd = p.add_run()
        rd.text = sdesc
        rd.font.size = Pt(9.5)
        rd.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    # Right: Screenshot image
    if os.path.exists(stage12_img):
        s5.shapes.add_picture(stage12_img, Inches(7.3), Inches(2.2), width=Inches(5.4))

    # ════════════════════════════════════════════════════════════════════════════
    # SLIDE 6: Implementation – Stage 3 & 4
    # ════════════════════════════════════════════════════════════════════════════
    s6 = prs.slides.add_slide(blank_layout)
    add_header(s6, "IMPLEMENTATION – STAGE 3 & 4", "SimulationCanvas & Environment Analysis")

    # Left: Steps
    c_s3 = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(2.2), Inches(5.8), Inches(4.8))
    c_s3.fill.solid()
    c_s3.fill.fore_color.rgb = WHITE
    c_s3.line.color.rgb = BORDER_COLOR
    tf_s3 = c_s3.text_frame
    tf_s3.margin_left = Inches(0.3)
    tf_s3.margin_top = Inches(0.25)
    p = tf_s3.paragraphs[0]
    r = p.add_run()
    r.text = "SimulationCanvas Initialization"
    r.font.name = "Arial"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = TEXT_DARK

    s3_steps = [
        ("01", "Build Section Closes", "Confirmed hardware configuration is locked and validated for compatibility."),
        ("02", "Simulation Initializes", "Robot configuration loaded into virtual Webots 3D environment with physics kinematics."),
        ("03", "Environment Parameters Applied", "Terrain friction, task goals, dynamic obstacle count, and lighting are set."),
        ("04", "Multi-Robot Navigation Simulated", "Robots follow independent A* waypoint paths with real-time 5-beam sensor raycasting and reactive obstacle avoidance.")
    ]
    for num, stitle, sdesc in s3_steps:
        p_num = tf_s3.add_paragraph()
        p_num.space_before = Pt(8)
        rn = p_num.add_run()
        rn.text = f"{num}  {stitle}"
        rn.font.size = Pt(11)
        rn.font.bold = True
        rn.font.color.rgb = ACCENT_BLUE

        p_desc = tf_s3.add_paragraph()
        p_desc.space_before = Pt(2)
        rd = p_desc.add_run()
        rd.text = sdesc
        rd.font.size = Pt(9.5)
        rd.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    # Right: Environment Analysis & Screenshot
    eval_card = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.7), Inches(2.2), Inches(6.0), Inches(1.3))
    eval_card.fill.solid()
    eval_card.fill.fore_color.rgb = CARD_BG
    eval_card.line.color.rgb = BORDER_COLOR
    tf_ec = eval_card.text_frame
    tf_ec.margin_left = Inches(0.25)
    tf_ec.margin_top = Inches(0.12)
    p = tf_ec.paragraphs[0]
    r = p.add_run()
    r.text = "Environment Analysis & Real-Time ML Evaluation"
    r.font.name = "Arial"
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = TEXT_DARK

    p = tf_ec.add_paragraph()
    p.space_before = Pt(3)
    r = p.add_run()
    r.text = "• Three-stage evaluation flow: Robot Parameters + Simulation State → ML Evaluation Engine → Dedicated External Performance Dashboard\n• Continuously recalculated dynamic score (0-100) based on actual simulation telemetry"
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    # Screenshot image
    if os.path.exists(stage34_img):
        s6.shapes.add_picture(stage34_img, Inches(6.7), Inches(3.65), width=Inches(6.0))

    # ════════════════════════════════════════════════════════════════════════════
    # SLIDE 7: System Architecture & State Management
    # ════════════════════════════════════════════════════════════════════════════
    s7 = prs.slides.add_slide(blank_layout)
    add_header(s7, "SYSTEM ARCHITECTURE", "System Architecture & State Management")

    if os.path.exists(arch_img):
        s7.shapes.add_picture(arch_img, Inches(0.6), Inches(2.2), width=Inches(12.133))

    # Architecture summary bullets card
    sum_card = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(5.8), Inches(12.133), Inches(1.2))
    sum_card.fill.solid()
    sum_card.fill.fore_color.rgb = CARD_BG
    sum_card.line.color.rgb = BORDER_COLOR
    tf_sc = sum_card.text_frame
    tf_sc.margin_left = Inches(0.3)
    tf_sc.margin_top = Inches(0.15)
    p = tf_sc.paragraphs[0]
    r = p.add_run()
    r.text = "Architecture & State Flow Highlights"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = TEXT_DARK

    p = tf_sc.add_paragraph()
    p.space_before = Pt(3)
    r = p.add_run()
    r.text = "• Seamless State Transfer: User Prompt → Parts List (BOM) → Simulation Config → Telemetry Package → ML Output Score.\n• Non-Destructive Reset: Resetting a simulation run resets telemetry, position, and battery drain without deleting saved configurations.\n• Decoupled Architecture: Next.js frontend, FastAPI backend REST service, and Webots 3D simulation engine communicate via structured JSON."
    r.font.size = Pt(9.5)
    r.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    # ════════════════════════════════════════════════════════════════════════════
    # SLIDE 8: Work Completed: Semester VI vs Semester VII
    # ════════════════════════════════════════════════════════════════════════════
    s8 = prs.slides.add_slide(blank_layout)
    add_header(s8, "EVALUATION CENTERPIECE", "Work Completed: Semester VI vs Semester VII")

    # Left: Semester VI
    c_s6 = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(2.2), Inches(5.0), Inches(4.2))
    c_s6.fill.solid()
    c_s6.fill.fore_color.rgb = WHITE
    c_s6.line.color.rgb = BORDER_COLOR
    c_s6.line.width = Pt(1.5)
    tf_s6 = c_s6.text_frame
    tf_s6.margin_left = Inches(0.3)
    tf_s6.margin_top = Inches(0.25)
    p = tf_s6.paragraphs[0]
    r = p.add_run()
    r.text = "Established in Semester VI"
    r.font.name = "Arial"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = TEXT_DARK

    sem6_items = [
        "Problem definition & scope",
        "Requirements specification",
        "Literature survey & research gap",
        "Dataset structure (11+ categories)",
        "Initial recommendation concept",
        "Initial simulation architecture",
        "System architecture & tech selection"
    ]
    for it in sem6_items:
        p = tf_s6.add_paragraph()
        p.space_before = Pt(6)
        r = p.add_run()
        r.text = f"•  {it}"
        r.font.size = Pt(11)
        r.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    # Right: Semester VII Implemented (Dark Card)
    c_s7 = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.8), Inches(2.2), Inches(6.9), Inches(4.2))
    c_s7.fill.solid()
    c_s7.fill.fore_color.rgb = DARK_NAVY
    c_s7.line.color.rgb = RGBColor(0x33, 0x41, 0x55)
    c_s7.line.width = Pt(1.5)
    tf_s7 = c_s7.text_frame
    tf_s7.margin_left = Inches(0.35)
    tf_s7.margin_top = Inches(0.25)
    p = tf_s7.paragraphs[0]
    r = p.add_run()
    r.text = "Implemented & Synchronized in Semester VII"
    r.font.name = "Arial"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = WHITE

    sem7_modules = [
        ("→ ChatbotInterface & Recommendation Engine", "Natural-language robot requirement parsing + budget & voltage-constrained component optimizer with Groq LLM explainer"),
        ("→ BuildSection & Electrical Compatibility", "Automatic component transfer to BOM, review/modification workflow, power budget audit, and configuration lock"),
        ("→ Webots 3D Multi-Robot Simulation", "Independent A* path navigation per robot, differential-drive kinematics, 5-beam LiDAR raycasting, orbit/chase/FPV camera modes, and .WBT project export"),
        ("→ Real-Time ML Evaluation & Dedicated Panel", "Dynamic 5-factor scoring (Nav 25%, Safety 25%, Goal 20%, Stability 15%, Energy 15%) relocated outside viewport into a dedicated telemetry dashboard")
    ]
    for mtitle, mdesc in sem7_modules:
        p = tf_s7.add_paragraph()
        p.space_before = Pt(6)
        rt = p.add_run()
        rt.text = f"{mtitle}\n"
        rt.font.size = Pt(10.5)
        rt.font.bold = True
        rt.font.color.rgb = RGBColor(0x38, 0xBD, 0xF8)
        rd = p.add_run()
        rd.text = mdesc
        rd.font.size = Pt(9.5)
        rd.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    # Bottom Callout Box
    res_card = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(6.55), Inches(12.133), Inches(0.65))
    res_card.fill.solid()
    res_card.fill.fore_color.rgb = RGBColor(0xEE, 0xF2, 0xF6)
    res_card.line.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    tf_rc = res_card.text_frame
    tf_rc.margin_left = Inches(0.25)
    tf_rc.margin_top = Inches(0.08)
    p = tf_rc.paragraphs[0]
    r = p.add_run()
    r.text = "Current Result: Project progressed from initial concept to a fully validated, end-to-end working system — Requirement → Hardware Selection → Robot Configuration → Webots 3D Simulation → Real-Time ML Evaluation."
    r.font.name = "Arial"
    r.font.size = Pt(9.5)
    r.font.bold = True
    r.font.color.rgb = TEXT_DARK

    # ════════════════════════════════════════════════════════════════════════════
    # SLIDE 9: Software Test Cases & Verification Results
    # ════════════════════════════════════════════════════════════════════════════
    s9 = prs.slides.add_slide(blank_layout)
    add_header(s9, "VERIFICATION & RESEARCH", "Software Test Cases & Verification Results")

    # Table of Test Cases (Left side: 8.2 inches width)
    rows = 9
    cols = 4
    table_shape = s9.shapes.add_table(rows, cols, Inches(0.6), Inches(2.2), Inches(8.3), Inches(4.5))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(0.9)
    tbl.columns[1].width = Inches(2.2)
    tbl.columns[2].width = Inches(3.8)
    tbl.columns[3].width = Inches(1.4)

    headers = ["ID", "Test Scenario", "Expected Result", "Status"]
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = DARK_NAVY
        p = cell.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = h
        r.font.name = "Arial"
        r.font.size = Pt(10)
        r.font.bold = True
        r.font.color.rgb = WHITE

    test_cases = [
        ("TC-01", "Valid chatbot prompt", "Robot configuration generated within budget", "PASSED"),
        ("TC-02", "Chatbot → Build transition", "Build modal & component BOM appears", "PASSED"),
        ("TC-03", "Recommendation transfer", "Components auto-populated into simulation parameters", "PASSED"),
        ("TC-04", "Modify components", "Updated configuration retained, weight/power recalculated", "PASSED"),
        ("TC-05", "Build → Simulation", "Webots 3D simulation initializes with kinematics", "PASSED"),
        ("TC-06", "Independent navigation", "Multiple robots execute independent dynamic A* paths", "PASSED"),
        ("TC-07", "Dynamic rating calculation", "Continuous 5-component rating updated from telemetry", "PASSED"),
        ("TC-08", "State persistence & Reset", "Reset clears run metrics without deleting saved project", "PASSED")
    ]

    for i, (tid, scen, exp, stat) in enumerate(test_cases):
        row_idx = i + 1
        bg = CARD_BG if i % 2 == 0 else WHITE
        for j, val in enumerate([tid, scen, exp, stat]):
            cell = tbl.cell(row_idx, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = val
            r.font.name = "Arial"
            r.font.size = Pt(9)
            if j == 3:
                r.font.bold = True
                r.font.color.rgb = EMERALD_GREEN
            elif j == 0:
                r.font.bold = True
                r.font.color.rgb = ACCENT_BLUE
            else:
                r.font.color.rgb = TEXT_DARK

    # Right: Research Status Card (3.6 inches width)
    res_box = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.1), Inches(2.2), Inches(3.6), Inches(4.5))
    res_box.fill.solid()
    res_box.fill.fore_color.rgb = WHITE
    res_box.line.color.rgb = BORDER_COLOR
    res_box.line.width = Pt(1.5)
    tf_res = res_box.text_frame
    tf_res.margin_left = Inches(0.25)
    tf_res.margin_top = Inches(0.2)

    p = tf_res.paragraphs[0]
    r = p.add_run()
    r.text = "Research Paper Status"
    r.font.name = "Arial"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = TEXT_DARK

    stages = [
        ("Literature Survey", "Completed", EMERALD_GREEN),
        ("Research Gap & Methodology", "Identified & Established", EMERALD_GREEN),
        ("System Implementation", "Completed & Synchronized", EMERALD_GREEN),
        ("Experimental Evaluation", "18 Pytest Tests Verified", EMERALD_GREEN),
        ("Paper Preparation & Submission", "IEEE Draft Ready", ACCENT_BLUE)
    ]
    for stitle, sstat, scol in stages:
        p_t = tf_res.add_paragraph()
        p_t.space_before = Pt(8)
        rt = p_t.add_run()
        rt.text = f"{stitle}\n"
        rt.font.size = Pt(10)
        rt.font.bold = True
        rt.font.color.rgb = TEXT_DARK

        p_s = tf_res.add_paragraph()
        p_s.space_before = Pt(1)
        rs = p_s.add_run()
        rs.text = f"✓  {sstat}"
        rs.font.size = Pt(9.5)
        rs.font.bold = True
        rs.font.color.rgb = scol

    # ════════════════════════════════════════════════════════════════════════════
    # SLIDE 10: Conclusion, Future Work & References
    # ════════════════════════════════════════════════════════════════════════════
    s10 = prs.slides.add_slide(blank_layout)
    add_header(s10, "CONCLUSION", "Conclusion, Future Work & References")

    # Left: Conclusion & Future Work
    c_c1 = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(2.2), Inches(5.9), Inches(4.8))
    c_c1.fill.solid()
    c_c1.fill.fore_color.rgb = CARD_BG
    c_c1.line.color.rgb = BORDER_COLOR
    tf_c1 = c_c1.text_frame
    tf_c1.margin_left = Inches(0.3)
    tf_c1.margin_top = Inches(0.2)

    p = tf_c1.paragraphs[0]
    r = p.add_run()
    r.text = "Conclusion"
    r.font.name = "Arial"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = TEXT_DARK

    p_desc = tf_c1.add_paragraph()
    p_desc.space_before = Pt(3)
    r_desc = p_desc.add_run()
    r_desc.text = "The project delivers a fully integrated robotics simulation workflow enabling users to:\n"
    r_desc.font.size = Pt(9.5)
    r_desc.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
    r_flow = p_desc.add_run()
    r_flow.text = "Describe Requirements → AI Recommendations → Configure Hardware → Webots 3D Simulation → Real-Time ML Evaluation\n\n"
    r_flow.font.size = Pt(9.5)
    r_flow.font.bold = True
    r_flow.font.color.rgb = ACCENT_BLUE

    r_aim = p_desc.add_run()
    r_aim.text = "The system significantly reduces early-stage design complexity and financial risk by providing virtual validation before physical prototyping."
    r_aim.font.size = Pt(9.5)
    r_aim.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    p_fw = tf_c1.add_paragraph()
    p_fw.space_before = Pt(10)
    r_fw = p_fw.add_run()
    r_fw.text = "Future Work"
    r_fw.font.name = "Arial"
    r_fw.font.size = Pt(13)
    r_fw.font.bold = True
    r_fw.font.color.rgb = TEXT_DARK

    fw_items = [
        "Expand component and environment dataset to drones and quadruped robots",
        "Implement Deep Reinforcement Learning (DRL) for dynamic multi-agent obstacle avoidance",
        "Add multi-robot cooperative swarm simulation tasks",
        "Benchmark ML evaluation models against real-world physical robot telemetry",
        "Complete publication submission and explore cloud container deployment"
    ]
    for f in fw_items:
        p = tf_c1.add_paragraph()
        p.space_before = Pt(3)
        r = p.add_run()
        r.text = f"•  {f}"
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(0x33, 0x41, 0x55)

    # Right: References (5 IEEE papers)
    c_ref = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(2.2), Inches(5.9), Inches(4.8))
    c_ref.fill.solid()
    c_ref.fill.fore_color.rgb = WHITE
    c_ref.line.color.rgb = BORDER_COLOR
    tf_ref = c_ref.text_frame
    tf_ref.margin_left = Inches(0.3)
    tf_ref.margin_top = Inches(0.2)

    p = tf_ref.paragraphs[0]
    r = p.add_run()
    r.text = "References"
    r.font.name = "Arial"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = TEXT_DARK

    refs = [
        ("1.", "S. M. Kargar et al., “Emerging Trends in Realistic Robotic Simulations: A Comprehensive Systematic Literature Review,” IEEE Access, vol. 12, pp. 191264–191287, 2024."),
        ("2.", "C. Calderon-Cordova et al., “A Deep Reinforcement Learning Framework for Control of Robotic Manipulators in Simulated Environments,” IEEE Access, vol. 12, pp. 103133–103161, 2024."),
        ("3.", "S. Y. Park et al., “Enhancement of Control Performance for Degraded Robot Manipulators Using Digital Twin and Proximal Policy Optimization,” IEEE Access, vol. 12, pp. 19569–19583, 2024."),
        ("4.", "S. E. Ada et al., “Bidirectional Progressive Neural Networks With Episodic Return Progress for Emergent Task Sequencing and Robotic Skill Transfer,” IEEE Access, vol. 12, pp. 69690–69699, 2024."),
        ("5.", "R. Mengacci et al., “An Open-Source ROS-Gazebo Toolbox for Simulating Robots With Compliant Actuators,” Frontiers in Robotics and AI, vol. 8, 2021, doi: 10.3389/frobt.2021.713083.")
    ]
    for num, cit in refs:
        p = tf_ref.add_paragraph()
        p.space_before = Pt(6)
        r_num = p.add_run()
        r_num.text = f"{num}  "
        r_num.font.size = Pt(9)
        r_num.font.bold = True
        r_num.font.color.rgb = ACCENT_BLUE
        r_cit = p.add_run()
        r_cit.text = cit
        r_cit.font.size = Pt(9)
        r_cit.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    out_file = "Budget_Based_Robot_Simulator_using_ML_Presentation.pptx"
    prs.save(out_file)
    print(f"Presentation generated successfully: {out_file}")

if __name__ == "__main__":
    create_deck()
