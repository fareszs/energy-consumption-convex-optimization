"""Build the 13-slide PowerPoint presentation for Project 4 (Members 1-7) with rendered LaTeX equations and all 6 project graphs."""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parents[1]
GRAPHS_DIR = PROJECT_ROOT / "results" / "graphs"
PRES_DIR = Path(__file__).resolve().parent
EQ_DIR = PRES_DIR / "equations"
OUTPUT_PPTX = PRES_DIR / "Energy_Consumption_Optimization_Presentation_v2.pptx"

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


# Render a LaTeX math expression to a crisp high-DPI PNG image using matplotlib mathtext.
def render_equation(latex: str, filename: str, fontsize: int = 18, color: str = "#0F172A") -> Path:
    EQ_DIR.mkdir(parents=True, exist_ok=True)
    out_path = EQ_DIR / filename
    fig = plt.figure(figsize=(8.0, 1.15), dpi=300)
    fig.patch.set_alpha(0.0)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    ax.text(
        0.5,
        0.5,
        latex,
        fontsize=fontsize,
        color=color,
        ha="center",
        va="center",
        transform=ax.transAxes,
    )
    fig.savefig(out_path, dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    return out_path


# Apply a solid background color to a PowerPoint slide.
def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


# Add the top navy header bar, accent strip, title, and member badge pill.
def add_header(slide, title: str, badge_text: str, badge_color: RGBColor = TEAL) -> None:
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.05), Inches(13.333), Inches(0.06))
    strip.fill.solid()
    strip.fill.fore_color.rgb = badge_color
    strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.18), Inches(9.5), Inches(0.7))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = WHITE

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


# Add the footer project label and slide number indicator.
def add_footer(slide, slide_num: int, total_slides: int = 13) -> None:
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


# Add a rounded content card with a colored left accent bar and bullet list.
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


# Add a styled equation box containing a rendered LaTeX image and optional caption.
def add_equation_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    eq_path: Path,
    accent: RGBColor = NAVY,
    eq_height: float = 0.72,
    caption: str = "",
) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = accent
    card.line.width = Pt(1.25)
    card.adjustments[0] = 0.04

    tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.1), Inches(width - 0.4), Inches(0.35))
    p = tb.text_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(13.5)
    p.font.bold = True
    p.font.color.rgb = accent

    slide.shapes.add_picture(
        str(eq_path),
        Inches(left + 0.25),
        Inches(top + 0.44),
        height=Inches(eq_height),
    )

    if caption:
        ctb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + height - 0.42), Inches(width - 0.4), Inches(0.34))
        ctf = ctb.text_frame
        ctf.word_wrap = True
        cp = ctf.paragraphs[0]
        cp.text = caption
        cp.font.size = Pt(11)
        cp.font.color.rgb = TEXT_MUTED


# Add a bordered KPI metric box with a centered value and label.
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


# Build all 13 slides for Members 1-7 and save the .pptx presentation.
def build() -> Path:
    # Pre-render crisp human-readable mathematical equations
    eq_orig_obj = render_equation(
        r"$\min_{x \in \mathbb{R}^{24}} \;\; f(x) = \sum_{t=0}^{23} p_t \, x_t = p^\top x$",
        "eq_orig_obj.png",
        fontsize=18,
    )
    eq_orig_cons = render_equation(
        r"$P_{\min,t} \leq x_t \leq P_{\max} \;\; (\forall t), \qquad \sum_{t=0}^{23} x_t = E_{\mathrm{total}} = 6.8354\;\mathrm{kWh}$",
        "eq_orig_cons.png",
        fontsize=16,
    )
    eq_feas = render_equation(
        r"$\sum_{t=0}^{23} P_{\min,t} = 2.2541 \;\leq\; E_{\mathrm{total}} = 6.8354 \;\leq\; 24\,P_{\max} = 17.7600$",
        "eq_feas.png",
        fontsize=16,
    )
    eq_jensen = render_equation(
        r"$f(\theta x + (1-\theta)y) = \theta f(x) + (1-\theta)f(y) \quad \forall\, \theta \in [0,1], \quad \nabla^2 f(x) = 0 \succeq 0$",
        "eq_jensen.png",
        fontsize=15,
    )
    eq_nonconv = render_equation(
        r"$\min_{x} \;\; \sum_{t=0}^{23} \left(p_t \sqrt{x_t} - \alpha x_t^2\right) + \beta \sum_{t=0}^{22} x_t x_{t+1} \qquad (\alpha = 0.25,\; \beta = 0.08)$",
        "eq_nonconv.png",
        fontsize=16,
        color="#9F1239",
    )
    eq_pwl = render_equation(
        r"$c_t(x_t) = \max_{k \in \{1,2,3\}} \left(s_{t,k}\,x_t + c_{t,k}\right), \qquad \min_{x} \sum_{t=0}^{23} c_t(x_t)$",
        "eq_pwl.png",
        fontsize=16,
        color="#5B21B6",
    )
    eq_pwl_cont = render_equation(
        r"$s_{t,k} = m_k \, p_t \;\; (m = [1.00,\; 1.25,\; 1.60]), \qquad c_{t,k} = c_{t,k-1} + (s_{t,k-1} - s_{t,k})\,b_k$",
        "eq_pwl_cont.png",
        fontsize=15,
        color="#5B21B6",
    )

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    total_slides = 13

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
    add_footer(s2, 2, total_slides)

    add_card(
        s2, 0.55, 1.35, 6.0, 2.55,
        "Real-World Problem",
        [
            "Electricity prices vary by hour (Time-of-Use tariff: 0.24 to 0.38 per kWh).",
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
            "Stage 2 (Non-Convex): Concave pricing, quadratic efficiency, bilinear coupling → local optima.",
            "Stage 3 (Restored Convex): Increasing-block PWL tariff → DCP-compliant global optimum.",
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

    # ── SLIDE 3: MEMBER 1 (EDA & HISTORICAL SERIES) ──────────────────────────
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3, SLATE_BG)
    add_header(s3, "Dataset & Exploratory Data Analysis (Part 1)", "MEMBER 1", TEAL)
    add_footer(s3, 3, total_slides)

    add_card(
        s3, 0.55, 1.32, 4.9, 5.5,
        "Data Cleaning & Preparation",
        [
            "Source: DE_KN_residential5_grid_import (2015-10-26 to 2019-05-01 UTC).",
            "Validated 1-hour consecutive intervals → 30,803 clean hourly records (5,242 interpolated flagged).",
            "Converted UTC timestamps to Europe/Berlin local time to align with household routines.",
            "Aggregated 24-hour average profile (daily_consumption.csv): total = 6.8354 kWh/day.",
            "Right: Full multi-year historical hourly consumption time series (cleaned_data.csv).",
        ],
        accent=TEAL, font_size=12.5,
    )
    if (GRAPHS_DIR / "historical_consumption.png").exists():
        s3.shapes.add_picture(str(GRAPHS_DIR / "historical_consumption.png"), Inches(5.65), Inches(1.45), width=Inches(7.15), height=Inches(5.1))

    # ── SLIDE 4: MEMBER 1 (24H PROFILE & PRICE) ──────────────────────────────
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4, SLATE_BG)
    add_header(s4, "24-Hour Load Profile & Time-of-Use Tariff (Part 2)", "MEMBER 1", TEAL)
    add_footer(s4, 4, total_slides)

    if (GRAPHS_DIR / "consumption_profile.png").exists():
        s4.shapes.add_picture(str(GRAPHS_DIR / "consumption_profile.png"), Inches(0.55), Inches(1.35), width=Inches(6.05), height=Inches(4.0))
    if (GRAPHS_DIR / "price_profile.png").exists():
        s4.shapes.add_picture(str(GRAPHS_DIR / "price_profile.png"), Inches(6.75), Inches(1.35), width=Inches(6.05), height=Inches(4.0))

    add_card(
        s4, 0.55, 5.5, 12.25, 1.35,
        "Key EDA Insight: Why Optimization Helps",
        [
            "Consumption peaks naturally in the evening (17:00–21:00, up to 0.426 kWh/h), which coincides with the highest electricity price (0.38/kWh).",
            "Shifting flexible consumption to off-peak night hours (00:00–06:00 at 0.24/kWh) directly lowers the daily bill without reducing total energy.",
        ],
        accent=TEAL, font_size=12.5,
    )

    # ── SLIDE 5: MEMBER 2 (MATHEMATICAL FORMULATION) ─────────────────────────
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5, SLATE_BG)
    add_header(s5, "Mathematical Formulation & Constraints", "MEMBER 2", NAVY)
    add_footer(s5, 5, total_slides)

    add_equation_card(
        s5, 0.55, 1.32, 6.0, 2.05,
        "Objective Function (Minimize Daily Cost)",
        eq_orig_obj, accent=NAVY, eq_height=0.82,
        caption="xₜ = consumption in hour t (kWh);  pₜ = hourly price. Baseline cost = 2.0475.",
    )
    add_equation_card(
        s5, 6.78, 1.32, 6.0, 2.05,
        "Operational & Energy-Balance Constraints",
        eq_orig_cons, accent=TEAL, eq_height=0.82,
        caption="P_min,t = 10th pct base load;  P_max = 0.74 kWh (95th pct);  E_total = 6.8354 kWh.",
    )
    add_equation_card(
        s5, 0.55, 3.6, 12.23, 1.65,
        "Necessary & Sufficient Feasibility Condition",
        eq_feas, accent=AMBER, eq_height=0.68,
        caption="Strictly feasible with wide slack on both sides.",
    )
    add_card(
        s5, 0.55, 5.45, 12.23, 1.4,
        "Why Equality (∑ xₜ = E_total) Instead of Inequality?",
        [
            "An inequality (∑ xₜ ≤ E_total) would trivially drop consumption to ∑ P_min,t = 2.254 kWh just to save money.",
            "Equality preserves the household's exact daily energy need while allowing flexible load shifting across hours.",
        ],
        accent=NAVY, font_size=12.5,
    )

    # ── SLIDE 6: MEMBER 3 (ORIGINAL CONVEX MODEL) ────────────────────────────
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6, SLATE_BG)
    add_header(s6, "Original Convex Optimization Model (CVXPY)", "MEMBER 3", TEAL)
    add_footer(s6, 6, total_slides)

    add_card(
        s6, 0.55, 1.35, 4.4, 5.45,
        "CVXPY Implementation & Results",
        [
            "Implemented in src/models/convex_model.py using CVXPY + CLARABEL LP solver.",
            "Original Daily Cost: 2.0475",
            "Optimal Daily Cost: 1.7663 (13.73% savings).",
            "Peak (17–21h, 0.38) & mid-peak (7–10h, 0.30) drop to base load P_min,t.",
            "Flexible energy shifts into off-peak night hours (0–6h, 0.24) near P_max = 0.74 kWh.",
            "Post-solve validation: min_slack ≥ 0, max_slack ≥ 0, energy_error = 8.9×10⁻¹⁵.",
        ],
        accent=TEAL, font_size=12.5,
    )
    if (GRAPHS_DIR / "original_model.png").exists():
        s6.shapes.add_picture(str(GRAPHS_DIR / "original_model.png"), Inches(5.15), Inches(1.45), width=Inches(7.65), height=Inches(5.2))

    # ── SLIDE 7: MEMBER 4 (CONVEXITY PROOF & DCP) ────────────────────────────
    s7 = prs.slides.add_slide(blank)
    set_slide_bg(s7, SLATE_BG)
    add_header(s7, "How & Why the Original Model Is Convex", "MEMBER 4", TEAL)
    add_footer(s7, 7, total_slides)

    add_equation_card(
        s7, 0.55, 1.32, 12.23, 1.6,
        "Convexity Condition (Jensen's Inequality & Hessian)",
        eq_jensen, accent=TEAL, eq_height=0.65,
        caption="An affine function satisfies Jensen's inequality with equality and has zero Hessian (positive semidefinite).",
    )

    add_card(
        s7, 0.55, 3.15, 6.0, 2.55,
        "Why Objective & Constraints Are Convex",
        [
            "Objective f(x) = ∑ pₜ xₜ is linear (affine) → both convex and concave.",
            "Box bounds xₜ ≥ P_min,t and xₜ ≤ P_max each define closed half-spaces (convex).",
            "Daily energy ∑ xₜ = E_total defines a hyperplane (convex).",
            "Intersection of convex sets = convex polyhedron → global optimum guaranteed.",
        ],
        accent=TEAL, font_size=12.5,
    )
    add_card(
        s7, 6.78, 3.15, 6.0, 2.55,
        "CVXPY DCP & Numerical Verification",
        [
            "CVXPY checks convexity syntactically via Disciplined Convex Programming (DCP).",
            "problem.is_dcp() = True for Original LP and Restored PWL; False for Non-Convex.",
            "Jensen numerical test (100 random feasible pairs): 0/100 violations.",
            "Feasible set convexity test: 0/100 violations (convexity_analysis.py).",
        ],
        accent=NAVY, font_size=12.5,
    )

    add_kpi_box(s7, 0.55, 5.88, 3.85, 1.05, "Original LP DCP", "True", TEAL)
    add_kpi_box(s7, 4.74, 5.88, 3.85, 1.05, "Jensen Violations", "0 / 100", TEAL)
    add_kpi_box(s7, 8.93, 5.88, 3.85, 1.05, "Hessian Min Eigenvalue", "0.0000 (PSD)", TEAL)

    # ── SLIDE 8: MEMBER 5 (NON-CONVEX CONDITIONS) ────────────────────────────
    s8 = prs.slides.add_slide(blank)
    set_slide_bg(s8, SLATE_BG)
    add_header(s8, "Conditions Introduced to Make the Model Non-Convex", "MEMBER 5", CORAL)
    add_footer(s8, 8, total_slides)

    add_equation_card(
        s8, 0.55, 1.32, 12.23, 1.7,
        "Modified Non-Convex Objective Function (src/models/nonconvex_model.py)",
        eq_nonconv, accent=CORAL, eq_height=0.72,
        caption="Feasible constraints remain identical; non-convexity is introduced through three nonlinear objective terms.",
    )

    add_card(
        s8, 0.55, 3.25, 4.0, 3.5,
        "1. Concave Pricing (pₜ √xₜ)",
        [
            "Models volume discounts where marginal cost decreases with usage.",
            "Second derivative: −(pₜ / 4)·xₜ^(−3/2) < 0.",
            "Strictly concave → minimizing it violates convexity.",
        ],
        accent=CORAL, font_size=12.5,
    )
    add_card(
        s8, 4.7, 3.25, 4.0, 3.5,
        "2. Quadratic Efficiency (−α xₜ²)",
        [
            "With α = 0.25 > 0, second derivative is −2α = −0.50 < 0.",
            "Strictly concave downward curvature.",
            "Rewards concentrating load in fewer hours.",
        ],
        accent=CORAL, font_size=12.5,
    )
    add_card(
        s8, 8.85, 3.25, 3.93, 3.5,
        "3. Bilinear Coupling (β xₜ xₜ₊₁)",
        [
            "With β = 0.08, models consecutive-hour appliance interaction.",
            "Indefinite Hessian off-diagonal entries (+β).",
            "Result: λ_min(H) = −1.6043 < 0, Jensen fails 100/100, DCP rejected.",
        ],
        accent=CORAL, font_size=12.5,
    )

    # ── SLIDE 9: MEMBER 5 (NON-CONVEX RESULTS & GRAPH) ───────────────────────
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9, SLATE_BG)
    add_header(s9, "Non-Convex Impact: DCP Rejection & Local Optima", "MEMBER 5", CORAL)
    add_footer(s9, 9, total_slides)

    add_card(
        s9, 0.55, 1.35, 4.5, 5.45,
        "Observed Non-Convex Behavior",
        [
            "CVXPY DCP Status: is_dcp() == False (solver rejects formulation).",
            "Solved via 8-start scipy SLSQP using analytical gradients.",
            "Local Optima Trap: Different initializations converge to distinct local minima from 2.2703 to 2.3903.",
            "Best equivalent linear bill: 1.8438 (worse than LP's 1.7663).",
            "Right: Concave cost curve vs. linear curve and shifted hourly profile.",
        ],
        accent=CORAL, font_size=12.5,
    )
    if (GRAPHS_DIR / "nonconvex_model.png").exists():
        s9.shapes.add_picture(str(GRAPHS_DIR / "nonconvex_model.png"), Inches(5.25), Inches(1.45), width=Inches(7.55), height=Inches(5.15))

    # ── SLIDE 10: MEMBER 6 (RESTORING CONVEXITY CONDITIONS) ──────────────────
    s10 = prs.slides.add_slide(blank)
    set_slide_bg(s10, SLATE_BG)
    add_header(s10, "Conditions Applied to Restore Convexity (PWL)", "MEMBER 6", PURPLE)
    add_footer(s10, 10, total_slides)

    add_equation_card(
        s10, 0.55, 1.32, 6.0, 1.85,
        "Restored Convex PWL Objective",
        eq_pwl, accent=PURPLE, eq_height=0.72,
        caption="Pointwise maximum of 3 affine tariff segments per hour.",
    )
    add_equation_card(
        s10, 6.78, 1.32, 6.0, 1.85,
        "Increasing Slopes & Continuity Condition",
        eq_pwl_cont, accent=PURPLE, eq_height=0.68,
        caption="Breakpoints b = (0.30, 0.50) kWh; strictly increasing multipliers guarantee convexity.",
    )

    add_card(
        s10, 0.55, 3.4, 4.5, 3.4,
        "Why It Is Convex Again",
        [
            "1. Removed concave (−α xₜ²) & bilinear (β xₜ xₜ₊₁) terms.",
            "2. Replaced pₜ√xₜ with increasing-block PWL tariff.",
            "3. Pointwise max of affine functions is convex; sum preserves convexity.",
            "4. Passes CVXPY DCP (is_dcp() = True), 0/100 Jensen violations.",
            "5. Global CLARABEL optimum: PWL = 1.8993 | Base bill = 1.8474 (9.77% saved).",
        ],
        accent=PURPLE, font_size=12,
    )
    if (GRAPHS_DIR / "restored_model.png").exists():
        s10.shapes.add_picture(str(GRAPHS_DIR / "restored_model.png"), Inches(5.25), Inches(3.38), width=Inches(7.55), height=Inches(3.55))

    # ── SLIDE 11: MEMBER 6 (TRADE-OFFS) ──────────────────────────────────────
    s11 = prs.slides.add_slide(blank)
    set_slide_bg(s11, SLATE_BG)
    add_header(s11, "Convexity Restoration: Trade-Off Analysis", "MEMBER 6", PURPLE)
    add_footer(s11, 11, total_slides)

    add_card(
        s11, 0.55, 1.4, 5.9, 5.1,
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
        s11, 6.8, 1.4, 5.9, 5.1,
        "What Was Lost / Compromised",
        [
            "Cannot directly model volume discounts (concave √xₜ) or economies of scale (−α xₜ²).",
            "Cannot capture non-convex inter-hour appliance couplings (β xₜ xₜ₊₁).",
            "Savings Trade-off: Base-tariff savings drop from 13.73% (Original LP) to 9.77% (Restored PWL) — a 3.96 pp trade-off for smoother hourly peaks.",
        ],
        accent=CORAL, font_size=13,
    )

    # ── SLIDE 12: MEMBER 7 (COMPARISON & INTEGRATION) ────────────────────────
    s12 = prs.slides.add_slide(blank)
    set_slide_bg(s12, SLATE_BG)
    add_header(s12, "System Integration & Final Model Comparison", "MEMBER 7", NAVY)
    add_footer(s12, 12, total_slides)

    rows, cols = 5, 6
    table_shape = s12.shapes.add_table(rows, cols, Inches(0.55), Inches(1.4), Inches(12.23), Inches(3.15))
    table = table_shape.table
    headers = ["Model", "Convex / DCP", "Objective Value", "Base Tariff Bill", "Jensen Violations", "Min Hessian Eig"]
    data_rows = [
        ["Original Baseline (x̄)", "—", "2.0475", "2.0475", "—", "—"],
        ["Original Convex LP", "Yes / True", "1.7663", "1.7663 (13.73% saved)", "0 / 100", "0.0000"],
        ["Non-Convex (SLSQP)", "No / False", "2.2703 (2.27–2.39)", "1.8438", "100 / 100", "−1.6043"],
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
        s12, 0.55, 4.85, 6.0, 2.0,
        "End-to-End Integration (main.py)",
        [
            "Runs all 3 models, DCP/Jensen/Hessian checks, CSV exports, and all 6 graphs.",
            "Zero manual intervention needed from raw data to final visualizations.",
        ],
        accent=NAVY, font_size=12.5,
    )
    add_card(
        s12, 6.78, 4.85, 6.0, 2.0,
        "Interactive Streamlit Presenter (gui/app.py)",
        [
            "Walks through Members 1–7 with live sliders for P_max, α, β, and Jensen trials.",
            "Built for live 20-minute TA evaluation and Q&A.",
        ],
        accent=TEAL, font_size=12.5,
    )

    # ── SLIDE 13: CONCLUSION & Q&A ───────────────────────────────────────────
    s13 = prs.slides.add_slide(blank)
    set_slide_bg(s13, NAVY)

    tb13 = s13.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(11.3), Inches(1.5))
    tf13 = tb13.text_frame
    p13 = tf13.paragraphs[0]
    p13.text = "Thank You & Live Demo"
    p13.alignment = PP_ALIGN.CENTER
    p13.font.size = Pt(46)
    p13.font.bold = True
    p13.font.color.rgb = WHITE

    sub13 = s13.shapes.add_textbox(Inches(1.5), Inches(3.75), Inches(10.3), Inches(1.2))
    stf13 = sub13.text_frame
    stf13.word_wrap = True
    sp13 = stf13.paragraphs[0]
    sp13.text = "All 7 project components integrated via main.py and interactive Streamlit dashboard (gui/app.py)."
    sp13.alignment = PP_ALIGN.CENTER
    sp13.font.size = Pt(20)
    sp13.font.color.rgb = RGBColor(148, 163, 184)

    cmd_box = s13.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(3.6), Inches(5.1), Inches(6.1), Inches(0.75))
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
