import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def create_pro_presentation(output_pptx="Autonomous_Choke_Control_Presentation.pptx"):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    blank_layout = prs.slide_layouts[6]

    # Color Palette
    NAVY = RGBColor(15, 23, 42)      # #0F172A
    CARD_BG = RGBColor(30, 41, 59)   # #1E293B
    RED = RGBColor(238, 49, 36)      # #EE3124
    GOLD = RGBColor(245, 158, 11)    # #F59E0B
    CYAN = RGBColor(0, 229, 255)     # #00E5FF
    GREEN = RGBColor(16, 185, 129)   # #10B981
    WHITE = RGBColor(255, 255, 255)
    LIGHT_GRAY = RGBColor(241, 245, 249)
    DARK_TEXT = RGBColor(15, 23, 42)

    img_choke = r"C:\Users\RESHWANTH\.gemini\antigravity\brain\f6217c24-5056-46e3-9b72-fd105e190217\choke_valve_diagram_1785083098183.jpg"
    img_mpc = r"C:\Users\RESHWANTH\.gemini\antigravity\brain\f6217c24-5056-46e3-9b72-fd105e190217\mpc_control_diagram_1785083136065.jpg"
    img_scen_b = r"C:\Users\RESHWANTH\.gemini\antigravity\scratch\choke_controller\deliverables\scenario_b___target_tracking_performance.png"
    img_scen_c = r"C:\Users\RESHWANTH\.gemini\antigravity\scratch\choke_controller\deliverables\scenario_c___infeasible_target_performance.png"

    # Slide Helper Functions
    def add_header(slide, title_text):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = NAVY
        bg.line.fill.background()

        banner = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.1))
        banner.fill.solid()
        banner.fill.fore_color.rgb = CARD_BG
        banner.line.color.rgb = RED
        banner.line.width = Pt(2)

        txBox = slide.shapes.add_textbox(Inches(0.6), Inches(0.2), Inches(12), Inches(0.7))
        tf = txBox.text_frame
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = RED

    # SLIDE 1: Title Page
    slide1 = prs.slides.add_slide(blank_layout)
    bg1 = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = NAVY

    if os.path.exists(img_choke):
        slide1.shapes.add_picture(img_choke, Inches(6.8), Inches(1.2), Inches(6.0), Inches(5.2))

    tx1 = slide1.shapes.add_textbox(Inches(0.6), Inches(0.8), Inches(6.0), Inches(2.0))
    p1 = tx1.text_frame.paragraphs[0]
    p1.text = "HONEYWELL CAMPUS HACKATHON 2026"
    p1.font.size = Pt(16)
    p1.font.bold = True
    p1.font.color.rgb = GOLD

    p2 = tx1.text_frame.add_paragraph()
    p2.text = "Autonomous Production Choke Controller\nfor a Single Naturally Flowing Oil Well"
    p2.font.size = Pt(24)
    p2.font.bold = True
    p2.font.color.rgb = WHITE

    card1 = slide1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(3.2), Inches(5.8), Inches(3.6))
    card1.fill.solid()
    card1.fill.fore_color.rgb = CARD_BG
    card1.line.color.rgb = RED
    card1.line.width = Pt(1.5)

    tf1 = card1.text_frame
    tf1.word_wrap = True
    info_items = [
        ("• Problem Statement ID:", " Honeywell-Choke-Control-01"),
        ("• Problem Statement Title:", " Autonomous Production Choke Controller"),
        ("• Theme:", " Smart Automation & Industrial Predictive Control"),
        ("• PS Category:", " Software Solution"),
        ("• Student Name:", " Kaki Reshwanth Kumar"),
        ("• Candidate ID:", " Registered Honeywell ID")
    ]
    for label, val in info_items:
        p = tf1.add_paragraph()
        run1 = p.add_run()
        run1.text = label
        run1.font.bold = True
        run1.font.size = Pt(13)
        run1.font.color.rgb = RED
        run2 = p.add_run()
        run2.text = val
        run2.font.size = Pt(13)
        run2.font.color.rgb = WHITE

    # SLIDE 2: Proposed Solution & Innovation
    slide2 = prs.slides.add_slide(blank_layout)
    add_header(slide2, "PROPOSED SOLUTION & INNOVATION")

    if os.path.exists(img_choke):
        slide2.shapes.add_picture(img_choke, Inches(7.2), Inches(1.3), Inches(5.6), Inches(3.4))

    c2_left = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.3), Inches(6.5), Inches(5.7))
    c2_left.fill.solid()
    c2_left.fill.fore_color.rgb = CARD_BG
    c2_left.line.color.rgb = RED

    tf2 = c2_left.text_frame
    tf2.word_wrap = True
    
    p = tf2.paragraphs[0]
    p.text = "Idea Title: Receding Horizon MPC with Active Safety Envelope Protection"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = RED

    sol_bullets = [
        "1. Proposed Solution Architecture:",
        "   • Autonomous MPC running at fixed 1-hour control steps (Ts = 1 hr) with prediction horizon (Hp = 5 hrs).",
        "   • Dynamic System Identification models continuous coupling between choke opening (u) and outputs (Q, WHP, FLP, BHP).",
        "   • Enforces actuator ramp limits (|Δu| ≤ 5%/hr) and choke opening bounds [0 - 100%].",
        "",
        "2. How It Addresses the Problem:",
        "   • Eliminates manual operator delays & inconsistent choke adjustments across large oilfields.",
        "   • Maximizes safe production rate while guaranteeing wellhead and reservoir pressure safety limits."
    ]
    for b in sol_bullets:
        p = tf2.add_paragraph()
        p.text = b
        p.font.size = Pt(12)
        p.font.color.rgb = WHITE if not b.startswith(("1.", "2.")) else GOLD
        p.font.bold = b.startswith(("1.", "2."))

    c2_right = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.2), Inches(4.9), Inches(5.6), Inches(2.1))
    c2_right.fill.solid()
    c2_right.fill.fore_color.rgb = CARD_BG
    c2_right.line.color.rgb = GOLD

    tf2_r = c2_right.text_frame
    tf2_r.word_wrap = True
    p = tf2_r.paragraphs[0]
    p.text = "💡 Innovation & Uniqueness:"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = GOLD

    p = tf2_r.add_paragraph()
    p.text = "• Envelope Boundary Fallback: When an unreachable target (220 bbl/hr) is requested (Scenario C), the controller automatically caps flow safely at max capacity (~158.4 bbl/hr) on the envelope boundary without violating pressure limits."
    p.font.size = Pt(12)
    p.font.color.rgb = WHITE

    # SLIDE 3: Technical Approach
    slide3 = prs.slides.add_slide(blank_layout)
    add_header(slide3, "TECHNICAL APPROACH & CONTROL METHODOLOGY")

    if os.path.exists(img_mpc):
        slide3.shapes.add_picture(img_mpc, Inches(7.2), Inches(1.3), Inches(5.6), Inches(5.7))

    c3 = slide3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.3), Inches(6.5), Inches(5.7))
    c3.fill.solid()
    c3.fill.fore_color.rgb = CARD_BG
    c3.line.color.rgb = RED

    tf3 = c3.text_frame
    tf3.word_wrap = True
    p = tf3.paragraphs[0]
    p.text = "Control System Architecture & Modeling:"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = RED

    tech_bullets = [
        "1. Technology Stack:",
        "   • Python 3, NumPy, SciPy, Matplotlib, Model Predictive Control (MPC).",
        "   • Physics-based IPR/TPR & Choke Hydraulics Simulator.",
        "",
        "2. Open-Loop System Identification:",
        "   • Empirical dataset step-tests (u = 30% to 65%) used to identify dynamic transfer models.",
        "   • Gains: KQ = +1.84 bbl/hr/%, K_WHP = -1.62 psi/%, K_FLP = -1.02 psi/%, K_BHP = -7.50 psi/%.",
        "",
        "3. Receding Horizon MPC Objective Function:",
        "   • Minimizes target tracking error + choke move smoothness + heavy quadratic barrier penalties:",
        "   J = sum[ (Q - Q_target)^2 + 0.5*(du)^2 + 1e6 * max(0, P_min - P_pred)^2 ]",
        "   • Evaluates candidate moves du in [-5%, +5%] at each 1-hr step."
    ]
    for b in tech_bullets:
        p = tf3.add_paragraph()
        p.text = b
        p.font.size = Pt(12)
        p.font.color.rgb = WHITE if not b.startswith(("1.", "2.", "3.")) else GOLD
        p.font.bold = b.startswith(("1.", "2.", "3."))

    # SLIDE 4: Feasibility and Viability
    slide4 = prs.slides.add_slide(blank_layout)
    add_header(slide4, "FEASIBILITY AND VIABILITY")

    card4_1 = slide4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.3), Inches(6.0), Inches(5.7))
    card4_1.fill.solid()
    card4_1.fill.fore_color.rgb = CARD_BG
    card4_1.line.color.rgb = GREEN

    tf4_1 = card4_1.text_frame
    tf4_1.word_wrap = True
    p = tf4_1.paragraphs[0]
    p.text = "1. Feasibility Analysis:"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = GREEN

    feas_items = [
        "• Low Computational Load: MPC optimization completes in < 5 ms per step, ideal for PLCs & edge controllers.",
        "• Standard Industrial Protocol Integration: Easily interfaces with OPC-UA, Modbus, and Honeywell Experion DCS.",
        "• Scalable Architecture: Can be replicated across multiple wells in a gathering network."
    ]
    for item in feas_items:
        p = tf4_1.add_paragraph()
        p.text = item
        p.font.size = Pt(13)
        p.font.color.rgb = WHITE

    card4_2 = slide4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.3), Inches(6.0), Inches(5.7))
    card4_2.fill.solid()
    card4_2.fill.fore_color.rgb = CARD_BG
    card4_2.line.color.rgb = GOLD

    tf4_2 = card4_2.text_frame
    tf4_2.word_wrap = True
    p = tf4_2.paragraphs[0]
    p.text = "2. Risk Mitigation & Overcoming Strategies:"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = GOLD

    risk_items = [
        "• Sensor Measurement Noise & Turbulence:",
        "  - Mitigated via discrete state filtering and prediction horizon smoothing.",
        "",
        "• Reservoir Pressure Depletion / Drawdown:",
        "  - Protected by hard quadratic barrier penalties enforcing WHP ≥ 215 psi and BHP ≥ 2850 psi.",
        "",
        "• Actuator Wear & Mechanical Stress:",
        "  - Choke ramp rate strictly capped at ≤ ±5%/hr, preventing hydraulic hammer."
    ]
    for item in risk_items:
        p = tf4_2.add_paragraph()
        p.text = item
        p.font.size = Pt(13)
        p.font.color.rgb = WHITE if not item.startswith("•") else RED
        p.font.bold = item.startswith("•")

    # SLIDE 5: Artifacts & Output Graphs
    slide5 = prs.slides.add_slide(blank_layout)
    add_header(slide5, "ARTIFACTS & EXPERIMENTAL OUTPUT RESULTS")

    if os.path.exists(img_scen_b):
        slide5.shapes.add_picture(img_scen_b, Inches(0.5), Inches(1.3), Inches(6.0), Inches(5.7))

    if os.path.exists(img_scen_c):
        slide5.shapes.add_picture(img_scen_c, Inches(6.8), Inches(1.3), Inches(6.0), Inches(5.7))

    # SLIDE 6: Simple Conclusion & References
    slide6 = prs.slides.add_slide(blank_layout)
    add_header(slide6, "SIMPLE CONCLUSION & RESEARCH REFERENCES")

    c6_left = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.3), Inches(7.0), Inches(5.7))
    c6_left.fill.solid()
    c6_left.fill.fore_color.rgb = CARD_BG
    c6_left.line.color.rgb = GREEN

    tf6_l = c6_left.text_frame
    tf6_l.word_wrap = True
    p = tf6_l.paragraphs[0]
    p.text = "🎯 Simple Conclusion (Key Takeaways):"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = GREEN

    conc_bullets = [
        "1. 🛡️ 100% Active Safety Envelope Protection:",
        "   Zero pressure violations across all scenarios. WHP was strictly maintained above 215 psi.",
        "",
        "2. ⚡ Smooth Autonomous Actuation:",
        "   Choke movement strictly bounded at ≤ 5%/hr, eliminating manual operator delay and equipment shock.",
        "",
        "3. 💰 Maximized Production Revenue:",
        "   For unreachable targets (Scenario C), the system automatically caps flow safely at max capacity (~158.4 bbl/hr)."
    ]
    for b in conc_bullets:
        p = tf6_l.add_paragraph()
        p.text = b
        p.font.size = Pt(13)
        p.font.color.rgb = WHITE if not b.startswith(("1.", "2.", "3.")) else GOLD
        p.font.bold = b.startswith(("1.", "2.", "3."))

    c6_right = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.8), Inches(1.3), Inches(5.0), Inches(5.7))
    c6_right.fill.solid()
    c6_right.fill.fore_color.rgb = CARD_BG
    c6_right.line.color.rgb = RED

    tf6_r = c6_right.text_frame
    tf6_r.word_wrap = True
    p = tf6_r.paragraphs[0]
    p.text = "📚 Research References:"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = RED

    refs = [
        "1. Sachdeva, R. et al. (1986): Orifice Flow Equations for Sub-Critical Flow in Production Chokes. SPE.",
        "2. Vogel, J. V. (1968): Inflow Performance Relationship for Solution Gas Drive Wells. JPT.",
        "3. Rawlings, J. B., Mayne, D. Q. (2017): Model Predictive Control: Theory & Design.",
        "4. Honeywell Process Solutions: Experion PKS Advanced Process Control Standards."
    ]
    for r in refs:
        p = tf6_r.add_paragraph()
        p.text = r
        p.font.size = Pt(11)
        p.font.color.rgb = WHITE

    prs.save(output_pptx)
    print(f"Professional PPTX presentation saved at: {output_pptx}")

if __name__ == '__main__':
    create_pro_presentation()
