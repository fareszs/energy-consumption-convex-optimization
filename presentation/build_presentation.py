"""Build the 12-slide PowerPoint presentation for Project 4 (Members 1-7)."""

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parents[1]
GRAPHS_DIR = PROJECT_ROOT / "results" / "graphs"
OUTPUT_PPTX = Path(__file__).resolve().parent / "Energy_Consumption_Optimization_Presentation.pptx"

# Color Palette
NAVY = RGBColor(15, 23, 42)        # #0F172A
SLATE_BG = RGBColor(248, 250, 252) # #F8FAFC
WHITE = RGBColor(255, 255, 255)
TEXT_DARK = RGBColor(30, 41, 59)   # #1E293B
TEXT_MUTED = RGBColor(100, 116, 139)
TEAL = RGBColor(13, 148, 136)      # #0D9488 (Convex)
CORAL = RGBColor(225, 29, 72)      # #E11D48 (Non-Convex)
PURPLE = RGBColor(109, 40, 217)    # #6D28D9 (Restored)
AMBER = RGBColor(217, 119, 6)      # #D97706
BORDER = RGBColor(203, 213, 225)   # #CBD5E1
CARD_BG = RGBColor(255, 255, 255)


def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, badge_text: str, badge_color: RGBColor = TEAL) -> None:
    # Top navy bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    # Accent strip under bar
    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.05), Inches(13.333), Inches(0.06))
    strip.fill.solid()
    strip.fill.fore_color.rgb = badge_color
    strip.line.fill.background()

    # Title text
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.18), Inches(9.5), Inches(0.7))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = WHITE

    # Member badge pill
    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.35), Inches(0.24), Inches(2.5), Inches(0.54))
    badge.fill.solid()
    badge.fill.fore_color.rgb = badge_color
    badge.line.fill.background()
    btf = badge.text_frame
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    bp.text = badge_text
    bp.alignment = PP_ALIGN.CENTER
    bp.font.size = Pt(13)
    bp.font.bold = True
    bp.font.color.rgb = WHITE


def add_footer(slide, slide_num: int, total_slides: int = 12) -> None:
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(7.08), Inches(10.0), Inches(0.3))
    p = tb.text_frame.paragraphs[0]
    p.text = "Project 4: Household Energy Consumption Optimization (CVXPY)"
    p.font.size = Pt(10)
    p.font.color.rgb = TEXT_MUTED

    num_tb = slide.shapes.add_textbox(Inches(11.8), Inches(7.08), Inches(1.0), Inches(0.3))
    np_ = num_tb.text_frame.paragraphs[0]
    np_.text = f"{slide_num} / {total_slides}"
    np_.alignment = PP_ALIGN.RIGHT
    np_.font.size = Pt(10)
    np_.font.bold = True
    np_.font.color.rgb = TEXT_MUTED


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    bullets: list[str],
    accent: RGBColor = TEAL,
    font_size: int = 13,
) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = BORDER
    card.line.width = Pt(1)
    card.adjustments[0] = 0.03

    # Left accent bar on card
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.12), Inches(0.08), Inches(height - 0.24))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.14), Inches(width - 0.36), Inches(height - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.size = Pt(15)
    p0.font.bold = True
    p0.font.color.rgb = NAVY
    p0.space_after = Pt(6)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = TEXT_DARK
        p.space_after = Pt(5)


def add_kpi_box(slide, left: float, top: float, width: float, height: float, label: str, value: str, color: RGBColor) -> None:
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = CARD_BG
    box.line.color.rgb = color
    box.line.width = Pt(1.75)
    box.adjustments[0] = 0.08

    tb = slide.shapes.add_textbox(Inches(left + 0.12), Inches(top + 0.12), Inches(width - 0.24), Inches(height - 0.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = value
    p1.alignment = PP_ALIGN.CENTER
    p1.font.size = Pt(22)
    p1.font.bold = True
    p1.font.color.rgb = color

    p2 = tf.add_paragraph()
    p2.text = label
    p2.alignment = PP_ALIGN.CENTER
    p2.font.size = Pt(11)
    p2.font.color.rgb = TEXT_MUTED


def build() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ── SLIDE 1: TITLE ───────────────────────────────────────────────────────
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, NAVY)

    accent_top = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.14))
    accent_top.fill.solid()
    accent_top.fill.fore_color.rgb = TEAL
    accent_top.line.fill.background()

    tag = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(1.25), Inches(3.7), Inches(0.45))
    tag.fill.solid()
    tag.fill.fore_color.rgb = TEAL
    tag.line.fill.background()
    tp = tag.text_frame.paragraphs[0]
    tp.text = "CONVEX OPTIMIZATION • PROJECT 4"
    tp.alignment = PP_ALIGN.CENTER
    tp.font.size = Pt(12)
    tp.font.bold = True
    tp.font.color.rgb = WHITE

    tb = s1.shapes.add_textbox(Inches(0.9), Inches(1.95), Inches(11.5), Inches(2.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Household Energy Consumption\nOptimization"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = WHITE

    sub = s1.shapes.add_textbox(Inches(0.9), Inches(4.05), Inches(11.0), Inches(0.9))
    stf = sub.text_frame
    stf.word_wrap = True
    sp = stf.paragraphs[0]
    sp.text = "From Real Smart-Meter Data to Convex LP, Non-Convex Modeling, Convexity Restoration (PWL), and Interactive Visualization"
    sp.font.size = Pt(18)
    sp.font.color.rgb = RGBColor(203, 213, 225)

    # Bottom roadmap pills for 7 members
    members = [
        ("M1", "Dataset & EDA"),
        ("M2", "Math Model"),
        ("M3", "Convex LP"),
        ("M4", "Convexity & DCP"),
        ("M5", "Non-Convex"),
        ("M6", "Restored PWL"),
        ("M7", "Integration & UI"),
    ]
    for i, (code, label) in enumerate(members):
        x = 0.9 + i * 1.67
        pill = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(5.55), Inches(1.55), Inches(0.85))
        pill.fill.solid()
        pill.fill.fore_color.rgb = RGBColor(30, 41, 59)
        pill.line.color.rgb = TEAL
        pill.line.width = Pt(1)
        ptf = pill.text_frame
        ptf.word_wrap = True
        pp1 = ptf.paragraphs[0]
        pp1.text = code
        pp1.alignment = PP_ALIGN.CENTER
        pp1.font.size = Pt(13)
        pp1.font.bold = True
        pp1.font.color.rgb = TEAL
        pp2 = ptf.add_paragraph()
        pp2.text = label
        pp2.alignment = PP_ALIGN.CENTER
        pp2.font.size = Pt(10.5)
        pp2.font.color.rgb = WHITE

    # ── SLIDE 2: PROJECT OVERVIEW ────────────────────────────────────────────
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2, SLATE_BG)
    add_header(s2, "Project Overview & Optimization Pipeline", "OVERVIEW", NAVY)
    add_footer(s2, 2)

    add_card(
        s2, 0.55, 1.35, 6.0, 2.55,
        "Real-World Problem",
        [
            "Electricity prices vary by hour (Time-of-Use tariff: 0.24 to 0.38 / kWh).",
            "Goal: Shift flexible household load from expensive peak hours to cheap off-peak hours.",
            "Constraint: Preserve total daily energy (6.8354 kWh) and essential base load per hour.",
        ],
        accent=NAVY, font_size=13,
    )
    add_card(
        s2, 6.78, 1.35, 6.0, 2.55,
        "Three-Stage Convexity Journey",
        [
            "Stage 1 (Original Convex LP): Linear cost, global optimum via CVXPY (CLARABEL).",
            "Stage 2 (Non-Convex): Concave pricing, quadratic efficiency, bilinear coupling -> local optima.",
            "Stage 3 (Restored Convex): Increasing-block PWL tariff -> DCP-compliant global optimum.",
        ],
        accent=TEAL, font_size=13,
    )

    add_kpi_box(s2, 0.55, 4.25, 2.85, 1.35, "Hourly Meter Readings", "30,803", NAVY)
    add_kpi_box(s2, 3.68, 4.25, 2.85, 1.35, "Daily Energy Budget", "6.835 kWh", TEAL)
    add_kpi_box(s2, 6.81, 4.25, 2.85, 1.35, "LP Cost Savings", "13.73%", TEAL)
    add_kpi_box(s2, 9.94, 4.25, 2.85, 1.35, "Restored PWL Savings", "9.77%", PURPLE)

    add_card(
        s2, 0.55, 5.82, 12.23, 1.05,
        "Team Structure (7 Members)",
        [
            "M1: Data & EDA  |  M2: Math Formulation  |  M3: Convex LP  |  M4: Convexity & DCP  |  M5: Non-Convex  |  M6: Restored PWL  |  M7: Integration & Visualization",
        ],
        accent=AMBER, font_size=12,
    )

    # ── SLIDE 3: MEMBER 1 ────────────────────────────────────────────────────
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3, SLATE_BG)
    add_header(s3, "Dataset & Exploratory Data Analysis", "MEMBER 1", TEAL)
    add_footer(s3, 3)

    add_card(
        s3, 0.55, 1.32, 5.1, 5.5,
        "Data Pipeline & Cleaning",
        [
            "Source: DE_KN_residential5_grid_import (2015-10-26 to 2019-05-01 UTC).",
            "Validated 1-hour consecutive intervals -> 30,803 clean hourly records (5,242 interpolated flagged).",
            "Converted UTC timestamps to Europe/Berlin local time to align with human activity.",
            "Aggregated 24-hour average profile (daily_consumption.csv): total = 6.8354 kWh/day.",
            "Constructed 24-hour Time-of-Use tariff (price_data.csv): 0.24 (night), 0.27 (midday/late), 0.30 (morning), 0.38 (evening peak 17–21h).",
        ],
        accent=TEAL, font_size=12,
    )

    if (GRAPHS_DIR / "consumption_profile.png").exists():
        s3.shapes.add_picture(str(GRAPHS_DIR / "consumption_profile.png"), Inches(5.85), Inches(1.32), width=Inches(6.95), height=Inches(2.65))
    if (GRAPHS_DIR / "price_profile.png").exists():
        s3.shapes.add_picture(str(GRAPHS_DIR / "price_profile.png"), Inches(5.85), Inches(4.12), width=Inches(6.95), height=Inches(2.70))

    # ── SLIDE 4: MEMBER 2 ────────────────────────────────────────────────────
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4, SLATE_BG)
    add_header(s4, "Mathematical Formulation & Constraints", "MEMBER 2", NAVY)
    add_footer(s4, 4)

    add_card(
        s4, 0.55, 1.35, 5.9, 2.5,
        "Decision Variables & Objective",
        [
            "Decision vector: x = (x_0, x_1, ..., x_23) in R^24 (kWh in hour t).",
            "Objective: Minimize total daily electricity cost:",
            "    min_x  sum_{t=0}^{23} p_t * x_t",
            "Baseline historical cost (plugging in x_bar): 2.0475 / day.",
        ],
        accent=NAVY, font_size=13,
    )
    add_card(
        s4, 6.75, 1.35, 6.0, 2.5,
        "Operational Constraints",
        [
            "1. Hourly Capacity Cap: x_t <= P_max = 0.74 kWh (95th percentile of historical load).",
            "2. Essential Base Load: x_t >= P_min,t (10th percentile per Berlin hour; fridge, router, standby).",
            "3. Daily Energy Conservation: sum_{t=0}^{23} x_t = E_total = 6.8354 kWh.",
            "Equality ensures load shifting without artificial energy starvation.",
        ],
        accent=TEAL, font_size=13,
    )
    add_card(
        s4, 0.55, 4.1, 12.2, 2.7,
        "Feasibility & Real-World Modeling Assumptions",
        [
            "Necessary & sufficient feasibility condition: sum(P_min,t) <= E_total <= 24 * P_max.",
            "Verified on data: 2.2541 kWh <= 6.8354 kWh <= 17.7600 kWh -> strictly feasible with wide slack.",
            "Why equality on total energy? An inequality (<= E_total) would trivially drop consumption to sum(P_min,t).",
            "Implementation: src/models/mathematical_model.py (EnergyModelData & check_feasibility).",
        ],
        accent=AMBER, font_size=13,
    )

    # ── SLIDE 5: MEMBER 3 ────────────────────────────────────────────────────
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5, SLATE_BG)
    add_header(s5, "Original Convex Optimization Model (CVXPY)", "MEMBER 3", TEAL)
    add_footer(s5, 5)

    add_card(
        s5, 0.55, 1.35, 4.4, 5.45,
        "CVXPY Implementation & Results",
        [
            "Implemented in src/models/convex_model.py using CVXPY + CLARABEL solver.",
            "Original Daily Cost: 2.0475",
            "Optimal Daily Cost: 1.7663 (13.73% savings).",
            "Behavior: Peak (17–21h, 0.38) & mid-peak (7–10h, 0.30) drop to P_min,t.",
            "Flexible energy shifts into off-peak night hours (0–6h, 0.24) near P_max = 0.74 kWh.",
            "Post-solve validation: min_slack >= 0, max_slack >= 0, energy_error = 8.9e-15.",
        ],
        accent=TEAL, font_size=12.5,
    )
    if (GRAPHS_DIR / "original_model.png").exists():
        s5.shapes.add_picture(str(GRAPHS_DIR / "original_model.png"), Inches(5.15), Inches(1.45), width=Inches(7.65), height=Inches(5.2))

    # ── SLIDE 6: MEMBER 4 ────────────────────────────────────────────────────
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6, SLATE_BG)
    add_header(s6, "Convexity Analysis & DCP Verification", "MEMBER 4", TEAL)
    add_footer(s6, 6)

    add_card(
        s6, 0.55, 1.35, 6.0, 2.65,
        "1. Mathematical Proof of Convexity",
        [
            "Objective f(x) = p^T x is affine: satisfies Jensen's inequality with equality.",
            "Hessian nabla^2 f(x) = 0 (positive semidefinite, min eigenvalue = 0.0).",
            "Constraints: x_t >= P_min,t and x_t <= P_max are half-spaces; sum(x_t) = E_total is a hyperplane.",
            "Intersection of convex sets is a convex polyhedron -> global LP optimum guaranteed.",
        ],
        accent=TEAL, font_size=12.5,
    )
    add_card(
        s6, 6.78, 1.35, 6.0, 2.65,
        "2. CVXPY DCP & Numerical Checks",
        [
            "DCP (Disciplined Convex Programming) checks atomic curvature & monotonicity syntactically.",
            "problem.is_dcp() returns True for Original LP and Restored PWL, False for Non-Convex.",
            "Numerical Jensen test (100 random feasible pairs): 0/100 violations for Original & Feasible Set.",
            "Implemented in src/analysis/convexity_analysis.py.",
        ],
        accent=NAVY, font_size=12.5,
    )

    add_kpi_box(s6, 0.55, 4.35, 3.85, 1.45, "Original LP DCP Status", "True", TEAL)
    add_kpi_box(s6, 4.74, 4.35, 3.85, 1.45, "Jensen Violations (100 trials)", "0 / 100", TEAL)
    add_kpi_box(s6, 8.93, 4.35, 3.85, 1.45, "Feasible Set Convexity", "True (0/100)", TEAL)

    add_card(
        s6, 0.55, 6.0, 12.23, 0.9,
        "Academic Key Point",
        ["Mathematical convexity is an intrinsic property of f and S; DCP is CVXPY's sufficient syntactic verifier."],
        accent=AMBER, font_size=12,
    )

    # ── SLIDE 7: MEMBER 5 ────────────────────────────────────────────────────
    s7 = prs.slides.add_slide(blank)
    set_slide_bg(s7, SLATE_BG)
    add_header(s7, "Non-Convex Modification & Local Optima", "MEMBER 5", CORAL)
    add_footer(s7, 7)

    add_card(
        s7, 0.55, 1.35, 4.55, 5.45,
        "Introducing Non-Convexity",
        [
            "Modified objective in src/models/nonconvex_model.py:",
            "  sum_t (p_t * sqrt(x_t) - 0.25 * x_t^2) + 0.08 * sum_t (x_t * x_{t+1})",
            "Why non-convex? sqrt(x_t) and -x_t^2 are strictly concave; x_t*x_{t+1} is bilinear.",
            "Hessian min eigenvalue: -1.6043 (< 0, indefinite/non-convex).",
            "Jensen's inequality fails: 100 / 100 trials violated (max gap 0.2292).",
            "CVXPY DCP rejects it (is_dcp() == False).",
            "8-start SLSQP finds multiple local optima: 2.2703 to 2.3903 (base bill 1.8438).",
        ],
        accent=CORAL, font_size=12,
    )
    if (GRAPHS_DIR / "nonconvex_model.png").exists():
        s7.shapes.add_picture(str(GRAPHS_DIR / "nonconvex_model.png"), Inches(5.3), Inches(1.5), width=Inches(7.5), height=Inches(5.1))

    # ── SLIDE 8: MEMBER 6 ────────────────────────────────────────────────────
    s8 = prs.slides.add_slide(blank)
    set_slide_bg(s8, SLATE_BG)
    add_header(s8, "Restoring Convexity (Piecewise-Linear Model)", "MEMBER 6", PURPLE)
    add_footer(s8, 8)

    add_card(
        s8, 0.55, 1.35, 4.55, 5.45,
        "Piecewise-Linear (PWL) Restoration",
        [
            "Removed concave quadratic (-alpha*x_t^2) and bilinear (beta*x_t*x_{t+1}) terms.",
            "Replaced p_t*sqrt(x_t) with convex increasing-block PWL tariff:",
            "  c_t(x_t) = max_k (s_{t,k} * x_t + c_{t,k})",
            "Breakpoints: 0.30 & 0.50 kWh; multipliers: 1.00, 1.25, 1.60 (strictly increasing slopes).",
            "Pointwise maximum of affine functions is convex & DCP-compliant (is_dcp() == True).",
            "Global CLARABEL optimum: PWL obj = 1.8993 | Base bill = 1.8474 (9.77% savings).",
        ],
        accent=PURPLE, font_size=12,
    )
    if (GRAPHS_DIR / "restored_model.png").exists():
        s8.shapes.add_picture(str(GRAPHS_DIR / "restored_model.png"), Inches(5.3), Inches(1.5), width=Inches(7.5), height=Inches(5.1))

    # ── SLIDE 9: MEMBER 6 TRADE-OFFS ─────────────────────────────────────────
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9, SLATE_BG)
    add_header(s9, "Convexity Restoration: Trade-Off Analysis", "MEMBER 6", PURPLE)
    add_footer(s9, 9)

    add_card(
        s9, 0.55, 1.4, 5.9, 4.9,
        "What Was Gained",
        [
            "Guaranteed Global Optimality: Every local optimum is globally optimal.",
            "Solver Determinism: Eliminates multi-start initialization sensitivity (unlike SLSQP's 2.2703–2.3903 spread).",
            "Polynomial-Time LP Tractability: Reformulated via epigraph variables and solved cleanly by CLARABEL.",
            "Peak-Shaving Behavior: Increasing-block tiers penalize spikes above 0.30/0.50 kWh, producing smoother night load.",
        ],
        accent=TEAL, font_size=13,
    )
    add_card(
        s9, 6.8, 1.4, 5.9, 4.9,
        "What Was Lost / Compromised",
        [
            "Cannot directly model volume discounts (concave sqrt(x_t)) or economies of scale (-alpha * x_t^2).",
            "Cannot capture non-convex inter-hour appliance couplings (beta * x_t * x_{t+1}).",
            "Savings Trade-off: Base-tariff savings drop from 13.73% (Original LP) to 9.77% (Restored PWL) — a 3.96 pp trade-off for smoother hourly peaks.",
        ],
        accent=CORAL, font_size=13,
    )

    # ── SLIDE 10: MEMBER 7 INTEGRATION ───────────────────────────────────────
    s10 = prs.slides.add_slide(blank)
    set_slide_bg(s10, SLATE_BG)
    add_header(s10, "System Integration & Interactive GUI", "MEMBER 7", NAVY)
    add_footer(s10, 10)

    add_card(
        s10, 0.55, 1.4, 6.0, 5.2,
        "End-to-End Python Pipeline (main.py)",
        [
            "1. Load & validate processed data (EnergyModelData).",
            "2. Solve Original Convex LP -> results/original/convex_results.csv.",
            "3. Solve Non-Convex Model (8-start SLSQP) -> results/nonconvex/nonconvex_results.csv.",
            "4. Solve Restored Convex PWL -> results/restored/restored_results.csv.",
            "5. Run full Convexity Analysis (DCP, Jensen, Hessian, Feasibility).",
            "6. Generate 4 analytical figures in results/graphs/.",
        ],
        accent=NAVY, font_size=13,
    )
    add_card(
        s10, 6.8, 1.4, 6.0, 5.2,
        "Interactive Streamlit Presentation GUI (gui/app.py)",
        [
            "Dedicated 7-Member walkthrough interface designed for live TA evaluation.",
            "Interactive Plotly charts: hover hourly values, compare load curves, inspect cost curves.",
            "Live parameter sliders: adjust P_max, non-convex alpha/beta, and PWL multipliers in real time.",
            "Live DCP, Jensen's inequality, and Hessian eigenvalue diagnostics.",
        ],
        accent=TEAL, font_size=13,
    )

    # ── SLIDE 11: MEMBER 7 COMPARISON TABLE ──────────────────────────────────
    s11 = prs.slides.add_slide(blank)
    set_slide_bg(s11, SLATE_BG)
    add_header(s11, "Final Model Comparison Across All Three Stages", "MEMBER 7", TEAL)
    add_footer(s11, 11)

    rows, cols = 5, 6
    table_shape = s11.shapes.add_table(rows, cols, Inches(0.55), Inches(1.5), Inches(12.23), Inches(3.2))
    table = table_shape.table
    headers = ["Model", "Convex / DCP", "Objective Value", "Base Tariff Bill", "Jensen Violations", "Min Hessian Eig"]
    data_rows = [
        ["Original Baseline (x_bar)", "—", "2.0475", "2.0475", "—", "—"],
        ["Original Convex LP", "Yes / True", "1.7663", "1.7663 (13.73% saved)", "0 / 100", "0.0000"],
        ["Non-Convex (SLSQP)", "No / False", "2.2703 (2.27–2.39)", "1.8438", "100 / 100", "-1.6043"],
        ["Restored Convex (PWL)", "Yes / True", "1.8993", "1.8474 (9.77% saved)", "0 / 100", "0.0000"],
    ]

    for c, h in enumerate(headers):
        cell = table.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER

    for r_idx, row_data in enumerate(data_rows, start=1):
        for c_idx, val in enumerate(row_data):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r_idx % 2 == 1 else RGBColor(241, 245, 249)
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(12.5)
            p.font.color.rgb = TEXT_DARK
            p.alignment = PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT

    add_card(
        s11, 0.55, 5.0, 12.23, 1.75,
        "Key Analytical Conclusions",
        [
            "Convexity guarantees global optimality and solver reliability; non-convexity introduces local optima and DCP rejection.",
            "Piecewise-linear increasing-block tariffs restore convexity cleanly while preventing extreme load concentration in off-peak hours.",
        ],
        accent=TEAL, font_size=13,
    )

    # ── SLIDE 12: CONCLUSION & Q&A ───────────────────────────────────────────
    s12 = prs.slides.add_slide(blank)
    set_slide_bg(s12, NAVY)

    tb12 = s12.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(11.3), Inches(1.5))
    tf12 = tb12.text_frame
    p12 = tf12.paragraphs[0]
    p12.text = "Thank You & Live Demo"
    p12.alignment = PP_ALIGN.CENTER
    p12.font.size = Pt(46)
    p12.font.bold = True
    p12.font.color.rgb = WHITE

    sub12 = s12.shapes.add_textbox(Inches(1.5), Inches(3.75), Inches(10.3), Inches(1.2))
    stf12 = sub12.text_frame
    stf12.word_wrap = True
    sp12 = stf12.paragraphs[0]
    sp12.text = "All 7 project components integrated via main.py and interactive Streamlit dashboard (gui/app.py)."
    sp12.alignment = PP_ALIGN.CENTER
    sp12.font.size = Pt(20)
    sp12.font.color.rgb = RGBColor(148, 163, 184)

    cmd_box = s12.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(3.6), Inches(5.1), Inches(6.1), Inches(0.75))
    cmd_box.fill.solid()
    cmd_box.fill.fore_color.rgb = RGBColor(30, 41, 59)
    cmd_box.line.color.rgb = TEAL
    cmd_box.line.width = Pt(1.5)
    cp_p = cmd_box.text_frame.paragraphs[0]
    cp_p.text = "streamlit run gui/app.py"
    cp_p.alignment = PP_ALIGN.CENTER
    cp_p.font.size = Pt(18)
    cp_p.font.bold = True
    cp_p.font.color.rgb = TEAL

    OUTPUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT_PPTX))
    return OUTPUT_PPTX


if __name__ == "__main__":
    out = build()
    print(f"Presentation saved to: {out}")
