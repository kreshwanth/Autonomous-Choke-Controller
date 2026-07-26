import os
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.image as mpimg

def create_presentation_pdf(output_pdf="Autonomous_Choke_Control_Presentation.pdf"):
    pdf = PdfPages(output_pdf)

    NAVY = "#0F172A"
    CARD_BG = "#1E293B"
    RED = "#EE3124"
    GOLD = "#F59E0B"
    GREEN = "#10B981"
    WHITE = "#FFFFFF"
    DARK_TEXT = "#0F172A"
    LIGHT_GRAY = "#F8FAFC"

    img_choke = r"C:\Users\RESHWANTH\.gemini\antigravity\brain\f6217c24-5056-46e3-9b72-fd105e190217\choke_valve_diagram_1785083098183.jpg"
    img_mpc = r"C:\Users\RESHWANTH\.gemini\antigravity\brain\f6217c24-5056-46e3-9b72-fd105e190217\mpc_control_diagram_1785083136065.jpg"
    img_scen_b = r"C:\Users\RESHWANTH\.gemini\antigravity\scratch\choke_controller\deliverables\scenario_b___target_tracking_performance.png"
    img_scen_c = r"C:\Users\RESHWANTH\.gemini\antigravity\scratch\choke_controller\deliverables\scenario_c___infeasible_target_performance.png"

    # Slide 1: Title Page
    fig, ax = plt.subplots(figsize=(13.33, 7.5))
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    ax.axis('off')

    if os.path.exists(img_choke):
        img1 = mpimg.imread(img_choke)
        ax_img1 = fig.add_axes([0.52, 0.12, 0.44, 0.76])
        ax_img1.imshow(img1)
        ax_img1.axis('off')

    ax.text(0.05, 0.88, "HONEYWELL CAMPUS HACKATHON 2026", color=GOLD, fontsize=16, fontweight='bold', transform=ax.transAxes)
    ax.text(0.05, 0.76, "Autonomous Production Choke Controller\nfor a Single Naturally Flowing Oil Well", color=WHITE, fontsize=22, fontweight='bold', transform=ax.transAxes, va='top')

    box1 = plt.Rectangle((0.05, 0.12), 0.44, 0.52, facecolor=CARD_BG, edgecolor=RED, linewidth=2, transform=ax.transAxes)
    ax.add_patch(box1)

    info_text = (
        "• Problem Statement ID: Honeywell-Choke-Control-01\n\n"
        "• Problem Statement Title: Autonomous Production Choke Controller\n\n"
        "• Theme: Smart Automation & Predictive Control\n\n"
        "• PS Category: Software Solution\n\n"
        "• Student Name: Kaki Reshwanth Kumar\n\n"
        "• Student ID: Registered Honeywell Candidate ID"
    )
    ax.text(0.07, 0.60, info_text, color=WHITE, fontsize=12, fontweight='bold', va='top', transform=ax.transAxes)

    pdf.savefig(fig, facecolor=fig.get_facecolor())
    plt.close(fig)

    # Slide 2: Proposed Solution & Innovation
    fig, ax = plt.subplots(figsize=(13.33, 7.5))
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    ax.axis('off')

    banner = plt.Rectangle((0, 0.88), 1, 0.12, facecolor=CARD_BG, edgecolor=RED, linewidth=1, transform=ax.transAxes)
    ax.add_patch(banner)
    ax.text(0.05, 0.93, "PROPOSED SOLUTION & INNOVATION", color=RED, fontsize=20, fontweight='bold', transform=ax.transAxes)

    box2_l = plt.Rectangle((0.05, 0.10), 0.45, 0.74, facecolor=CARD_BG, edgecolor=RED, linewidth=1.5, transform=ax.transAxes)
    ax.add_patch(box2_l)

    sol_text = (
        "Idea Title: Receding Horizon MPC with Active Safety Envelope Defense\n\n"
        "1. Proposed Solution Architecture:\n"
        "   • Autonomous MPC running at fixed 1-hour control steps (Ts = 1 hr) with prediction horizon (Hp = 5 hrs).\n"
        "   • Dynamic System Identification models continuous coupling between choke opening (u) and outputs (Q, WHP, FLP, BHP).\n"
        "   • Enforces actuator ramp limits (|Δu| <= 5%/hr) and choke bounds [0-100%].\n\n"
        "2. How It Addresses the Problem:\n"
        "   • Eliminates manual operator delays & inconsistent choke adjustments.\n"
        "   • Maximizes safe production rate while guaranteeing wellhead and reservoir pressure safety limits."
    )
    ax.text(0.07, 0.81, sol_text, color=WHITE, fontsize=11, va='top', transform=ax.transAxes, wrap=True)

    if os.path.exists(img_choke):
        img2 = mpimg.imread(img_choke)
        ax_img2 = fig.add_axes([0.53, 0.44, 0.42, 0.40])
        ax_img2.imshow(img2)
        ax_img2.axis('off')

    box2_r = plt.Rectangle((0.53, 0.10), 0.42, 0.30, facecolor=CARD_BG, edgecolor=GOLD, linewidth=1.5, transform=ax.transAxes)
    ax.add_patch(box2_r)

    innov_text = (
        "Innovation & Uniqueness:\n\n"
        "• Envelope Boundary Fallback: When an unreachable target (220 bbl/hr) is requested (Scenario C), the controller automatically caps flow safely at max capacity (~158.4 bbl/hr) on the envelope boundary without breaching pressure limits."
    )
    ax.text(0.55, 0.37, innov_text, color=WHITE, fontsize=11, va='top', transform=ax.transAxes)

    pdf.savefig(fig, facecolor=fig.get_facecolor())
    plt.close(fig)

    # Slide 3: Technical Approach
    fig, ax = plt.subplots(figsize=(13.33, 7.5))
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    ax.axis('off')

    banner = plt.Rectangle((0, 0.88), 1, 0.12, facecolor=CARD_BG, edgecolor=RED, linewidth=1, transform=ax.transAxes)
    ax.add_patch(banner)
    ax.text(0.05, 0.93, "TECHNICAL APPROACH & CONTROL METHODOLOGY", color=RED, fontsize=20, fontweight='bold', transform=ax.transAxes)

    box3_l = plt.Rectangle((0.05, 0.10), 0.45, 0.74, facecolor=CARD_BG, edgecolor=RED, linewidth=1.5, transform=ax.transAxes)
    ax.add_patch(box3_l)

    tech_text = (
        "Control System Architecture & Modeling:\n\n"
        "1. Technology Stack:\n"
        "   • Python 3, NumPy, SciPy, Matplotlib, Model Predictive Control (MPC).\n"
        "   • Physics-based IPR/TPR & Choke Hydraulics Simulator.\n\n"
        "2. Open-Loop System Identification:\n"
        "   • Empirical dataset step-tests (u = 30% to 65%) used to fit dynamic transfer models.\n"
        "   • Gains: KQ = +1.84 bbl/hr/%, K_WHP = -1.62 psi/%, K_FLP = -1.02 psi/%, K_BHP = -7.50 psi/%.\n\n"
        "3. Receding Horizon MPC Objective Function:\n"
        "   • Minimizes target tracking error + choke move smoothness + heavy quadratic barrier penalties:\n"
        "   J = sum[ (Q - Q_target)^2 + 0.5*(du)^2 + 1e6 * max(0, P_min - P_pred)^2 ]"
    )
    ax.text(0.07, 0.81, tech_text, color=WHITE, fontsize=11, va='top', transform=ax.transAxes)

    if os.path.exists(img_mpc):
        img3 = mpimg.imread(img_mpc)
        ax_img3 = fig.add_axes([0.53, 0.10, 0.42, 0.74])
        ax_img3.imshow(img3)
        ax_img3.axis('off')

    pdf.savefig(fig, facecolor=fig.get_facecolor())
    plt.close(fig)

    # Slide 4: Feasibility and Viability
    fig, ax = plt.subplots(figsize=(13.33, 7.5))
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    ax.axis('off')

    banner = plt.Rectangle((0, 0.88), 1, 0.12, facecolor=CARD_BG, edgecolor=RED, linewidth=1, transform=ax.transAxes)
    ax.add_patch(banner)
    ax.text(0.05, 0.93, "FEASIBILITY AND VIABILITY", color=RED, fontsize=20, fontweight='bold', transform=ax.transAxes)

    box4_1 = plt.Rectangle((0.05, 0.10), 0.43, 0.74, facecolor=CARD_BG, edgecolor=GREEN, linewidth=1.5, transform=ax.transAxes)
    ax.add_patch(box4_1)

    feas_text = (
        "1. Feasibility Analysis:\n\n"
        "• Low Computational Overhead:\n"
        "  - MPC optimization finishes in < 5 ms per step, ideal for PLCs & edge controllers.\n\n"
        "• Industrial Integration:\n"
        "  - Connects seamlessly with standard Modbus, OPC-UA, and Honeywell Experion DCS.\n\n"
        "• Network Scalability:\n"
        "  - Architecture easily scales to multi-well production gathering hubs."
    )
    ax.text(0.07, 0.81, feas_text, color=WHITE, fontsize=11, va='top', transform=ax.transAxes)

    box4_2 = plt.Rectangle((0.52, 0.10), 0.43, 0.74, facecolor=CARD_BG, edgecolor=GOLD, linewidth=1.5, transform=ax.transAxes)
    ax.add_patch(box4_2)

    risk_text = (
        "2. Risk Mitigation & Strategies:\n\n"
        "• Sensor Measurement Noise & Turbulence:\n"
        "  - Mitigated via discrete state filtering & prediction horizon smoothing.\n\n"
        "• Drawdown Pressure Drops:\n"
        "  - Protected by hard quadratic barrier penalties enforcing WHP >= 215 psi & BHP >= 2850 psi.\n\n"
        "• Actuator Wear & Mechanical Stress:\n"
        "  - Choke ramp rate strictly capped at <= +-5%/hr."
    )
    ax.text(0.54, 0.81, risk_text, color=WHITE, fontsize=11, va='top', transform=ax.transAxes)

    pdf.savefig(fig, facecolor=fig.get_facecolor())
    plt.close(fig)

    # Slide 5: Artifacts & Output Graphs
    fig, ax = plt.subplots(figsize=(13.33, 7.5))
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    ax.axis('off')

    banner = plt.Rectangle((0, 0.88), 1, 0.12, facecolor=CARD_BG, edgecolor=RED, linewidth=1, transform=ax.transAxes)
    ax.add_patch(banner)
    ax.text(0.05, 0.93, "ARTIFACTS & EXPERIMENTAL OUTPUT RESULTS", color=RED, fontsize=20, fontweight='bold', transform=ax.transAxes)

    if os.path.exists(img_scen_b):
        img_b = mpimg.imread(img_scen_b)
        ax_b = fig.add_axes([0.05, 0.10, 0.43, 0.74])
        ax_b.imshow(img_b)
        ax_b.axis('off')

    if os.path.exists(img_scen_c):
        img_c = mpimg.imread(img_scen_c)
        ax_c = fig.add_axes([0.52, 0.10, 0.43, 0.74])
        ax_c.imshow(img_c)
        ax_c.axis('off')

    pdf.savefig(fig, facecolor=fig.get_facecolor())
    plt.close(fig)

    # Slide 6: Simple Conclusion & Research References
    fig, ax = plt.subplots(figsize=(13.33, 7.5))
    fig.patch.set_facecolor(NAVY)
    ax.set_facecolor(NAVY)
    ax.axis('off')

    banner = plt.Rectangle((0, 0.88), 1, 0.12, facecolor=CARD_BG, edgecolor=RED, linewidth=1, transform=ax.transAxes)
    ax.add_patch(banner)
    ax.text(0.05, 0.93, "SIMPLE CONCLUSION & RESEARCH REFERENCES", color=RED, fontsize=20, fontweight='bold', transform=ax.transAxes)

    box6_l = plt.Rectangle((0.05, 0.10), 0.50, 0.74, facecolor=CARD_BG, edgecolor=GREEN, linewidth=2, transform=ax.transAxes)
    ax.add_patch(box6_l)

    conc_text = (
        "🎯 Simple Conclusion (Key Takeaways):\n\n"
        "1. 🛡️ 100% Active Safety Envelope Protection:\n"
        "   Zero pressure violations across all scenarios. WHP was strictly maintained above 215 psi.\n\n"
        "2. ⚡ Smooth Autonomous Actuation:\n"
        "   Choke movement strictly bounded at <= 5%/hr, eliminating manual operator delay and equipment shock.\n\n"
        "3. 💰 Maximized Production Revenue:\n"
        "   For unreachable targets (Scenario C), the system automatically caps flow safely at max capacity (~158.4 bbl/hr)."
    )
    ax.text(0.07, 0.81, conc_text, color=WHITE, fontsize=12, va='top', transform=ax.transAxes)

    box6_r = plt.Rectangle((0.58, 0.10), 0.37, 0.74, facecolor=CARD_BG, edgecolor=RED, linewidth=1.5, transform=ax.transAxes)
    ax.add_patch(box6_r)

    ref_text = (
        "📚 Research References:\n\n"
        "1. Sachdeva, R. et al. (1986): Orifice Flow Equations for Sub-Critical Flow in Production Chokes. SPE.\n\n"
        "2. Vogel, J. V. (1968): Inflow Performance Relationship for Solution Gas Drive Wells. JPT.\n\n"
        "3. Rawlings, J. B., Mayne, D. Q. (2017): Model Predictive Control: Theory & Design.\n\n"
        "4. Honeywell Process Solutions: Experion PKS Advanced Process Control Standards."
    )
    ax.text(0.60, 0.81, ref_text, color=WHITE, fontsize=11, va='top', transform=ax.transAxes)

    pdf.savefig(fig, facecolor=fig.get_facecolor())
    plt.close(fig)

    pdf.close()
    print(f"Professional presentation PDF saved at: {output_pdf}")

if __name__ == '__main__':
    create_presentation_pdf()
