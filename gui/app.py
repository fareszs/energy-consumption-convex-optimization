"""Interactive Streamlit Presentation Dashboard for Project 4 (Members 1-7)."""

from pathlib import Path
import sys
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.analysis.convexity_analysis import (
    _sample_feasible_pairs,
    check_feasible_region_convexity,
    check_jensens_inequality,
    nonconvex_hessian_min_eigenvalue,
    run_convexity_analysis,
)
from src.data.data_loader import load_historical_data, load_daily_profile, load_price_data
from src.models.convex_model import solve_convex_model, validate_solution
from src.models.mathematical_model import EnergyModelData, check_feasibility, load_model_data
from src.models.nonconvex_model import (
    NONCONVEX_ALPHA,
    NONCONVEX_BETA,
    nonconvex_objective,
    solve_nonconvex_model,
)
from src.models.restored_model import (
    PWL_BREAKPOINTS,
    PWL_MULTIPLIERS,
    restored_pwl_hourly_cost,
    solve_restored_model,
)

# ── PAGE CONFIG & STYLING ────────────────────────────────────────────────────
st.set_page_config(
    page_title="Energy Consumption Optimization | Project 4",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .main-banner {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        padding: 1.4rem 1.8rem;
        border-radius: 12px;
        border-left: 6px solid #0D9488;
        color: #F8FAFC;
        margin-bottom: 1.2rem;
    }
    .main-banner h1 {
        margin: 0;
        font-size: 1.85rem;
        color: #FFFFFF;
    }
    .main-banner p {
        margin: 0.35rem 0 0 0;
        color: #CBD5E1;
        font-size: 0.98rem;
    }
    .member-badge {
        display: inline-block;
        background: #0D9488;
        color: #FFFFFF;
        padding: 0.22rem 0.75rem;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.8rem;
        letter-spacing: 0.04em;
        margin-bottom: 0.45rem;
    }
    .card-box {
        background: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.8rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ── CACHED DATA & BASELINE SOLVES ────────────────────────────────────────────
# Load and cache processed historical, daily, and tariff datasets.
@st.cache_data(show_spinner=False)
def get_base_data():
    data = load_model_data()
    historical = load_historical_data()
    daily = load_daily_profile()
    prices_df = load_price_data()
    return data, historical, daily, prices_df


# Solve and cache all three models and convexity checks for instant navigation.
@st.cache_data(show_spinner=False)
def get_default_solutions():
    data = load_model_data()
    conv = solve_convex_model(data=data, save_results=False)
    nonconv = solve_nonconvex_model(data=data, save_results=False)
    rest = solve_restored_model(data=data, save_results=False)
    analysis = run_convexity_analysis(data=data)
    return conv, nonconv, rest, analysis


data, historical_df, daily_df, price_df = get_base_data()
conv_res, nonconv_res, rest_res, analysis_res = get_default_solutions()


# Render a styled section header banner with a Member badge.
def banner(badge: str, title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="main-banner">
            <span class="member-badge">{badge}</span>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ── SIDEBAR NAVIGATION ───────────────────────────────────────────────────────
st.sidebar.title("⚡ Project 4 Presenter")
st.sidebar.caption("20-Minute Walkthrough (Members 1–7)")

SECTIONS = [
    "0. Overview & Presentation Guide",
    "1. Member 1 — Dataset & EDA",
    "2. Member 2 — Mathematical Formulation",
    "3. Member 3 — Original Convex Model",
    "4. Member 4 — Convexity & DCP Analysis",
    "5. Member 5 — Non-Convex Modification",
    "6. Member 6 — Restoring Convexity (PWL)",
    "7. Member 7 — Full Comparison & Integration",
]

choice = st.sidebar.radio("Navigate Section", SECTIONS, index=0)

st.sidebar.divider()
st.sidebar.markdown("**Quick Model Summary**")
st.sidebar.metric("Baseline Daily Cost", f"{data.original_cost:.4f}")
st.sidebar.metric(
    "Convex LP Cost",
    f"{conv_res['total_cost']:.4f}",
    f"-{conv_res['savings_pct']:.2f}%",
)
st.sidebar.metric(
    "Restored PWL Base Bill",
    f"{rest_res['linear_tariff_bill']:.4f}",
    f"-{rest_res['savings_pct']:.2f}%",
)


# ── SECTION 0: OVERVIEW ──────────────────────────────────────────────────────
if choice == SECTIONS[0]:
    banner(
        "PROJECT 4 • OVERVIEW",
        "Household Energy Consumption Optimization",
        "Convex LP → Non-Convex Modification → Convexity Restoration (PWL) using Python & CVXPY",
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Historical Readings", f"{len(historical_df):,}", "Europe/Berlin")
    c2.metric("Daily Energy (E_total)", f"{data.e_total:.4f} kWh", "Preserved")
    c3.metric("Original LP Savings", f"{conv_res['savings_pct']:.2f}%", "Global Optimum")
    c4.metric("Restored PWL Savings", f"{rest_res['savings_pct']:.2f}%", "Global Optimum")

    st.subheader("Three-Stage Model Comparison")
    summary_df = pd.DataFrame(
        [
            {
                "Model": "Original Baseline (x̄)",
                "Convex?": "—",
                "CVXPY DCP": "—",
                "Objective Value": f"{data.original_cost:.4f}",
                "Base Tariff Bill": f"{data.original_cost:.4f}",
                "Min Hessian Eig": "—",
                "Jensen Violations": "—",
            },
            {
                "Model": "Original Convex LP (Member 3)",
                "Convex?": "Yes",
                "CVXPY DCP": str(conv_res["is_dcp"]),
                "Objective Value": f"{conv_res['total_cost']:.4f}",
                "Base Tariff Bill": f"{conv_res['total_cost']:.4f}",
                "Min Hessian Eig": f"{analysis_res['original_convex']['hessian_min_eigenvalue']:.4f}",
                "Jensen Violations": f"{analysis_res['original_convex']['jensen_test']['violations']}/100",
            },
            {
                "Model": "Non-Convex SLSQP (Member 5)",
                "Convex?": "No",
                "CVXPY DCP": str(nonconv_res["dcp_rejection"]["is_dcp"]),
                "Objective Value": f"{nonconv_res['nonconvex_objective']:.4f}",
                "Base Tariff Bill": f"{nonconv_res['linear_tariff_bill']:.4f}",
                "Min Hessian Eig": f"{analysis_res['nonconvex']['hessian_min_eigenvalue']:.4f}",
                "Jensen Violations": f"{analysis_res['nonconvex']['jensen_test']['violations']}/100",
            },
            {
                "Model": "Restored Convex PWL (Member 6)",
                "Convex?": "Yes",
                "CVXPY DCP": str(rest_res["is_dcp"]),
                "Objective Value": f"{rest_res['total_pwl_cost']:.4f}",
                "Base Tariff Bill": f"{rest_res['linear_tariff_bill']:.4f}",
                "Min Hessian Eig": f"{analysis_res['restored_convex']['hessian_min_eigenvalue']:.4f}",
                "Jensen Violations": f"{analysis_res['restored_convex']['jensen_test']['violations']}/100",
            },
        ]
    )
    st.dataframe(summary_df, use_container_width=True, hide_index=True)

    st.subheader("20-Minute Presentation Pacing Guide")
    pacing_df = pd.DataFrame(
        [
            {"Time": "0:00 – 2:30", "Section": "Member 1: Dataset & EDA", "Key Point": "30,803 smart-meter rows, UTC→Berlin, 6.8354 kWh/day, ToU tariff"},
            {"Time": "2:30 – 5:00", "Section": "Member 2: Math Formulation", "Key Point": "Variables x_0..x_23, P_min,t, P_max=0.74, equality sum(x)=E_total"},
            {"Time": "5:00 – 8:00", "Section": "Member 3: Original Convex LP", "Key Point": "CVXPY CLARABEL solution, peak→off-peak shift, 13.73% savings"},
            {"Time": "8:00 – 11:00", "Section": "Member 4: Convexity & DCP", "Key Point": "Affine objective + polyhedral set, Jensen 0/100, problem.is_dcp()"},
            {"Time": "11:00 – 14:30", "Section": "Member 5: Non-Convex Model", "Key Point": "sqrt(x), -x^2, x_t*x_{t+1} -> Hessian=-1.6043, local optima spread"},
            {"Time": "14:30 – 17:30", "Section": "Member 6: Restored Convex", "Key Point": "Increasing-block PWL max_k(s*x+c), DCP=True, trade-off analysis"},
            {"Time": "17:30 – 20:00", "Section": "Member 7: Integration & Q&A", "Key Point": "Side-by-side comparison & live interactive parameter demo"},
        ]
    )
    st.table(pacing_df)


# ── SECTION 1: MEMBER 1 ──────────────────────────────────────────────────────
elif choice == SECTIONS[1]:
    banner(
        "MEMBER 1",
        "Dataset & Exploratory Data Analysis",
        "Smart-meter cleaning (DE_KN_residential5_grid_import), Europe/Berlin aggregation, and Time-of-Use pricing",
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Clean Hourly Records", f"{len(historical_df):,}")
    c2.metric("Interpolated Intervals", f"{int(historical_df['is_interpolated'].sum()):,}", "17.0%")
    c3.metric("Mean Hourly Load", f"{historical_df['consumption_kwh'].mean():.4f} kWh")
    c4.metric("Max Hourly Load", f"{historical_df['consumption_kwh'].max():.4f} kWh")

    col_left, col_right = st.columns(2)

    with col_left:
        fig_prof = go.Figure()
        fig_prof.add_trace(
            go.Scatter(
                x=daily_df["hour"],
                y=daily_df["average_consumption_kwh"],
                mode="lines+markers",
                name="Mean (kWh)",
                line=dict(color="#0D9488", width=3),
            )
        )
        fig_prof.add_trace(
            go.Scatter(
                x=daily_df["hour"],
                y=daily_df["median_consumption_kwh"],
                mode="lines+markers",
                name="Median (kWh)",
                line=dict(color="#64748B", width=2, dash="dash"),
            )
        )
        fig_prof.update_layout(
            title="24-Hour Household Consumption Profile (Europe/Berlin)",
            xaxis_title="Hour of Day (Europe/Berlin)",
            yaxis_title="Consumption (kWh)",
            xaxis=dict(dtick=2),
            height=400,
        )
        st.plotly_chart(fig_prof, use_container_width=True)

    with col_right:
        tier_colors = {"off_peak": "#0D9488", "mid_peak": "#D97706", "peak": "#E11D48"}
        bar_colors = [tier_colors.get(cat, "#3B82F6") for cat in price_df["price_category"]]
        fig_price = go.Figure(
            go.Bar(
                x=price_df["hour"],
                y=price_df["price_per_kwh"],
                marker_color=bar_colors,
                text=[f"{p:.2f}" for p in price_df["price_per_kwh"]],
                textposition="outside",
                customdata=price_df["price_category"],
                hovertemplate="Hour %{x}: %{y:.2f} / kWh (%{customdata})<extra></extra>",
            )
        )
        fig_price.update_layout(
            title="Hourly Time-of-Use Electricity Tariff",
            xaxis_title="Hour of Day (Europe/Berlin)",
            yaxis_title="Price per kWh",
            xaxis=dict(dtick=2),
            yaxis=dict(range=[0, 0.45]),
            height=400,
        )
        st.plotly_chart(fig_price, use_container_width=True)

    with st.expander("View Historical Meter Time Series (Daily Resampled) & Raw Table"):
        daily_hist = (
            historical_df.set_index("utc_timestamp")["consumption_kwh"]
            .resample("D")
            .sum()
            .reset_index()
        )
        fig_hist = go.Figure(
            go.Scatter(
                x=daily_hist["utc_timestamp"],
                y=daily_hist["consumption_kwh"],
                mode="lines",
                line=dict(color="#1E293B", width=1.2),
                name="Daily Total (kWh)",
            )
        )
        fig_hist.update_layout(
            title="Historical Daily Electricity Consumption (2015–2019)",
            xaxis_title="Date (UTC)",
            yaxis_title="Daily Consumption (kWh)",
            height=330,
        )
        st.plotly_chart(fig_hist, use_container_width=True)
        st.dataframe(daily_df, use_container_width=True, hide_index=True)


# ── SECTION 2: MEMBER 2 ──────────────────────────────────────────────────────
elif choice == SECTIONS[2]:
    banner(
        "MEMBER 2",
        "Mathematical Formulation & Constraints",
        "Translating the real-world household scheduling problem into a 24-hour constrained optimization model",
    )

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Objective & Decision Variables")
        st.latex(r"x = (x_0, x_1, \dots, x_{23}) \in \mathbb{R}^{24} \quad [\text{kWh/hour}]")
        st.latex(r"\min_{x} \; f(x) = \sum_{t=0}^{23} p_t x_t")
        st.markdown(
            """
            - **$x_t$**: Optimized electricity consumption in hour $t$ (kWh).
            - **$p_t$**: Time-of-Use electricity price in hour $t$.
            - **$\\bar{x}_t$**: Historical average consumption (baseline cost = **2.0475**).
            """
        )

    with col2:
        st.subheader("Operational Constraints")
        st.latex(r"P_{\min,t} \le x_t \le P_{\max}, \quad t = 0, \dots, 23")
        st.latex(r"\sum_{t=0}^{23} x_t = E_{\text{total}} = 6.8354 \text{ kWh}")
        st.markdown(
            """
            - **$P_{\\min,t}$** (10th percentile per Berlin hour): Essential base load (fridge, router, standby).
            - **$P_{\\max} = 0.74\\text{ kWh}$** (95th percentile): Prevents unrealistic hourly spikes.
            - **Equality $\\sum x_t = E_{\\text{total}}$**: Shifts load in time without starving the household.
            """
        )

    st.divider()
    st.subheader("Interactive Feasibility Sandbox")
    st.write("Test the necessary & sufficient feasibility condition: $\\sum P_{\\min,t} \\le E_{\\text{total}} \\le 24 \\cdot P_{\\max}$")
    p_max_test = st.slider(
        "Adjust Hourly Capacity Limit P_max (kWh)",
        min_value=0.15,
        max_value=1.20,
        value=float(round(data.p_max, 2)),
        step=0.01,
    )
    test_data = EnergyModelData(
        hours=data.hours,
        prices=data.prices,
        price_categories=data.price_categories,
        original_consumption=data.original_consumption,
        p_min=data.p_min,
        p_max=p_max_test,
        e_total=data.e_total,
        original_cost=data.original_cost,
    )
    feas = check_feasibility(test_data)
    f1, f2, f3, f4 = st.columns(4)
    f1.metric("sum(P_min,t)", f"{feas['sum_p_min']:.4f} kWh")
    f2.metric("E_total", f"{feas['e_total']:.4f} kWh")
    f3.metric("24 * P_max", f"{feas['sum_p_max']:.4f} kWh")
    f4.metric("Feasible?", "YES" if feas["feasible"] else "INFEASIBLE")
    if not feas["feasible"]:
        st.error("Infeasible! Either 24 * P_max < E_total or P_max < max(P_min,t).")
    else:
        st.success("Feasible! The polyhedral feasible region is non-empty.")


# ── SECTION 3: MEMBER 3 ──────────────────────────────────────────────────────
elif choice == SECTIONS[3]:
    banner(
        "MEMBER 3",
        "Original Convex Optimization Model (CVXPY)",
        "Global Linear Programming (LP) minimization of daily electricity cost",
    )

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Solver Backend", conv_res["solver_backend"])
    k2.metric("Original Cost", f"{conv_res['original_cost']:.4f}")
    k3.metric("Optimal Cost", f"{conv_res['total_cost']:.4f}", f"-{conv_res['savings_pct']:.2f}%")
    k4.metric("CVXPY is_dcp()", str(conv_res["is_dcp"]))

    df_c = conv_res["results_df"]
    c_left, c_right = st.columns(2)

    with c_left:
        fig_lp = go.Figure()
        fig_lp.add_trace(
            go.Scatter(
                x=df_c["hour"],
                y=df_c["p_max_kwh"],
                mode="lines",
                line=dict(width=0),
                showlegend=False,
            )
        )
        fig_lp.add_trace(
            go.Scatter(
                x=df_c["hour"],
                y=df_c["p_min_kwh"],
                mode="lines",
                fill="tonexty",
                fillcolor="rgba(13, 148, 136, 0.14)",
                line=dict(width=0),
                name="Feasible Band [P_min, P_max]",
            )
        )
        fig_lp.add_trace(
            go.Scatter(
                x=df_c["hour"],
                y=df_c["original_consumption_kwh"],
                mode="lines+markers",
                name="Original Profile",
                line=dict(color="#64748B", width=2),
            )
        )
        fig_lp.add_trace(
            go.Scatter(
                x=df_c["hour"],
                y=df_c["optimized_consumption_kwh"],
                mode="lines+markers",
                name="Convex LP Optimal",
                line=dict(color="#0D9488", width=3),
            )
        )
        fig_lp.update_layout(
            title="Original vs. Convex LP Hourly Load Profile",
            xaxis_title="Hour of Day (Europe/Berlin)",
            yaxis_title="Consumption (kWh)",
            xaxis=dict(dtick=2),
            height=420,
        )
        st.plotly_chart(fig_lp, use_container_width=True)

    with c_right:
        fig_cost = go.Figure()
        fig_cost.add_trace(
            go.Bar(
                x=df_c["hour"],
                y=df_c["original_cost"],
                name=f"Original ({df_c['original_cost'].sum():.4f})",
                marker_color="#64748B",
            )
        )
        fig_cost.add_trace(
            go.Bar(
                x=df_c["hour"],
                y=df_c["optimized_cost"],
                name=f"Convex LP ({df_c['optimized_cost'].sum():.4f})",
                marker_color="#0D9488",
            )
        )
        fig_cost.update_layout(
            title=f"Hourly Cost Comparison (Savings: {conv_res['savings_pct']:.2f}%)",
            xaxis_title="Hour of Day (Europe/Berlin)",
            yaxis_title="Hourly Cost",
            barmode="group",
            xaxis=dict(dtick=2),
            height=420,
        )
        st.plotly_chart(fig_cost, use_container_width=True)

    val = conv_res["validation"]
    st.info(
        f"**Post-Solve Constraint Validation:** `all_valid={val['all_valid']}` | "
        f"`min_slack={val['min_slack']:.2e}` | `max_slack={val['max_slack']:.4f}` | "
        f"`energy_error={val['energy_error']:.2e}`"
    )


# ── SECTION 4: MEMBER 4 ──────────────────────────────────────────────────────
elif choice == SECTIONS[4]:
    banner(
        "MEMBER 4",
        "Convexity Analysis & CVXPY DCP Verification",
        "Mathematical proof of convexity, Jensen's inequality verification, and Disciplined Convex Programming (DCP)",
    )

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Mathematical Proof (Original Model)")
        st.markdown(
            """
            1. **Affine Objective:** $f(x) = p^\\top x$ satisfies
               $$f(\\theta x + (1-\\theta)y) = \\theta f(x) + (1-\\theta)f(y)$$
               with equality for all $\\theta \\in [0, 1]$, and its Hessian is $\\nabla^2 f(x) = 0 \\succeq 0$.
            2. **Convex Feasible Set:**
               - $x_t \\ge P_{\\min,t}$ and $x_t \\le P_{\\max}$ define closed **half-spaces**.
               - $\\sum_{t=0}^{23} x_t = E_{\\text{total}}$ defines a **hyperplane**.
               - Their intersection is a **convex polyhedron**.
            3. **Conclusion:** Minimizing a convex function over a convex set guarantees every local optimum is globally optimal.
            """
        )

    with col2:
        st.subheader("CVXPY DCP Verification")
        dcp = analysis_res["dcp"]
        dcp_df = pd.DataFrame(
            [
                {"Model": "Original Convex LP", "problem.is_dcp()": dcp["original_is_dcp"], "Why": "Linear objective + linear constraints"},
                {"Model": "Non-Convex Model", "problem.is_dcp()": dcp["nonconvex_is_dcp"], "Why": "Minimizing concave sqrt(x), -x^2 & bilinear x_t*x_{t+1}"},
                {"Model": "Restored Convex PWL", "problem.is_dcp()": dcp["restored_is_dcp"], "Why": "Sum of pointwise max of affine functions + linear constraints"},
            ]
        )
        st.dataframe(dcp_df, use_container_width=True, hide_index=True)

        st.subheader("Interactive Jensen's Inequality Tester")
        n_trials = st.slider("Number of random feasible pairs (theta*x + (1-theta)*y)", 20, 300, 100, step=20)
        pairs = _sample_feasible_pairs(data, n_trials=n_trials, seed=123)
        feas_test = check_feasible_region_convexity(data, pairs=pairs)
        j_orig = check_jensens_inequality(lambda x: float(np.dot(data.prices, x)), data, pairs=pairs)
        j_nc = check_jensens_inequality(lambda x: nonconvex_objective(x, data.prices), data, pairs=pairs)

        jc1, jc2, jc3 = st.columns(3)
        jc1.metric("Feasible Set Violations", f"{feas_test['violations']} / {n_trials}")
        jc2.metric("Original LP Violations", f"{j_orig['violations']} / {n_trials}")
        jc3.metric("Non-Convex Violations", f"{j_nc['violations']} / {n_trials}", f"max gap {j_nc['max_violation']:.4f}")


# ── SECTION 5: MEMBER 5 ──────────────────────────────────────────────────────
elif choice == SECTIONS[5]:
    banner(
        "MEMBER 5",
        "Non-Convex Model Modification",
        "Introducing concave pricing, concave quadratic efficiency, and bilinear inter-hour coupling",
    )

    st.latex(
        r"\min_{x} \; \sum_{t=0}^{23} \left(p_t \sqrt{x_t} - \alpha x_t^2\right) + \beta \sum_{t=0}^{22} x_t x_{t+1}"
    )

    c_ctrl1, c_ctrl2, c_ctrl3 = st.columns(3)
    alpha = c_ctrl1.slider("alpha (concave -alpha * x_t^2)", 0.0, 0.60, float(NONCONVEX_ALPHA), 0.05)
    beta = c_ctrl2.slider("beta (bilinear x_t * x_{t+1})", 0.0, 0.25, float(NONCONVEX_BETA), 0.02)
    n_starts = c_ctrl3.slider("SLSQP Multi-Start Runs", 2, 16, 8, 1)

    live_nc = solve_nonconvex_model(
        data=data, alpha=alpha, beta=beta, n_restarts=n_starts, save_results=False
    )
    min_eig = nonconvex_hessian_min_eigenvalue(data.original_consumption, data.prices, alpha=alpha, beta=beta)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("CVXPY is_dcp()", str(live_nc["dcp_rejection"]["is_dcp"]))
    m2.metric("Min Hessian Eigenvalue", f"{min_eig:.4f}", "Negative -> Non-Convex" if min_eig < 0 else "PSD")
    m3.metric("Best Non-Convex Obj", f"{live_nc['nonconvex_objective']:.4f}")
    m4.metric("Base Tariff Bill", f"{live_nc['linear_tariff_bill']:.4f}")

    col_a, col_b = st.columns(2)
    with col_a:
        x_grid = np.linspace(0.05, data.p_max, 200)
        p_ref = float(np.max(data.prices))
        fig_curve = go.Figure()
        fig_curve.add_trace(go.Scatter(x=x_grid, y=p_ref * x_grid, name="Linear (Convex): p*x", line=dict(color="#0D9488", width=2.5)))
        fig_curve.add_trace(
            go.Scatter(
                x=x_grid,
                y=p_ref * np.sqrt(x_grid) - alpha * (x_grid**2),
                name=f"Non-Convex: p*sqrt(x) - {alpha:.2f}*x^2",
                line=dict(color="#E11D48", width=3),
            )
        )
        fig_curve.update_layout(
            title="Single-Hour Cost vs. Consumption (Peak Price 0.38)",
            xaxis_title="Hourly Consumption x_t (kWh)",
            yaxis_title="Hourly Cost Term",
            height=400,
        )
        st.plotly_chart(fig_curve, use_container_width=True)

    with col_b:
        optima = live_nc["local_optima_found"]
        fig_starts = go.Figure(
            go.Bar(
                x=[f"Start {i+1}" for i in range(len(optima))],
                y=optima,
                marker_color=["#0D9488" if v == min(optima) else "#E11D48" for v in optima],
                text=[f"{v:.4f}" for v in optima],
                textposition="outside",
            )
        )
        fig_starts.update_layout(
            title=f"Multi-Start SLSQP Local Optima (min={min(optima):.4f}, max={max(optima):.4f})",
            yaxis_title="Objective Value Found",
            yaxis=dict(range=[min(optima) * 0.95, max(optima) * 1.05]),
            height=400,
        )
        st.plotly_chart(fig_starts, use_container_width=True)


# ── SECTION 6: MEMBER 6 ──────────────────────────────────────────────────────
elif choice == SECTIONS[6]:
    banner(
        "MEMBER 6",
        "Restoring Convexity via Piecewise-Linear (PWL) Tariff",
        "Removing concave/bilinear terms and modeling increasing-block tariffs as a convex pointwise maximum",
    )

    st.latex(
        r"c_t(x_t) = \max_{k \in \{1,2,3\}} \left(s_{t,k} x_t + c_{t,k}\right), \quad "
        r"\text{breakpoints } (0.30, 0.50), \; \text{multipliers } (1.00, 1.25, 1.60)"
    )

    r1, r2, r3, r4 = st.columns(4)
    r1.metric("CVXPY is_dcp()", str(rest_res["is_dcp"]))
    r2.metric("Solver Backend", rest_res["solver_backend"])
    r3.metric("PWL Objective", f"{rest_res['total_pwl_cost']:.4f}")
    r4.metric("Base Tariff Bill", f"{rest_res['linear_tariff_bill']:.4f}", f"-{rest_res['savings_pct']:.2f}%")

    col_p1, col_p2 = st.columns(2)
    with col_p1:
        x_grid = np.linspace(0.05, data.p_max, 200)
        p_ref = float(np.max(data.prices))
        fig_pwl = go.Figure()
        fig_pwl.add_trace(go.Scatter(x=x_grid, y=p_ref * x_grid, name="Original Linear (Convex)", line=dict(color="#0D9488", dash="dash")))
        fig_pwl.add_trace(
            go.Scatter(
                x=x_grid,
                y=p_ref * np.sqrt(x_grid) - NONCONVEX_ALPHA * (x_grid**2),
                name="Non-Convex (Concave)",
                line=dict(color="#E11D48", dash="dot"),
            )
        )
        fig_pwl.add_trace(
            go.Scatter(
                x=x_grid,
                y=restored_pwl_hourly_cost(x_grid, np.full_like(x_grid, p_ref)),
                name="Restored PWL (Convex)",
                line=dict(color="#6D28D9", width=3),
            )
        )
        for bp in PWL_BREAKPOINTS:
            fig_pwl.add_vline(x=bp, line_dash="dash", line_color="#6D28D9", opacity=0.45)
        fig_pwl.update_layout(
            title="Cost Function Comparison (Peak Price 0.38)",
            xaxis_title="Hourly Consumption x_t (kWh)",
            yaxis_title="Hourly Cost Term",
            height=410,
        )
        st.plotly_chart(fig_pwl, use_container_width=True)

    with col_p2:
        st.subheader("Trade-Off Analysis: Gained vs. Lost")
        st.success(
            "**Gained:**\n"
            "- Guaranteed **global optimality** and solver determinism (no multi-start dependence).\n"
            "- **Polynomial-time LP tractability** via epigraph reformulation in CVXPY (`CLARABEL`).\n"
            "- **Peak shaving**: Increasing-block tiers spread night load smoothly (`0.30–0.50 kWh`) instead of saturating hours 1–6 at `0.74 kWh`."
        )
        st.warning(
            "**Lost / Compromised:**\n"
            "- Cannot directly model volume discounts ($p_t\\sqrt{x_t}$) or economies of scale ($-\\alpha x_t^2$).\n"
            "- Cannot capture non-convex inter-hour appliance couplings ($\\beta x_t x_{t+1}$).\n"
            "- Trades **3.96 percentage points** of base-tariff savings (`13.73%` → `9.77%`) for smoother hourly peaks."
        )


# ── SECTION 7: MEMBER 7 ──────────────────────────────────────────────────────
elif choice == SECTIONS[7]:
    banner(
        "MEMBER 7",
        "Full Comparison, Integration & Export",
        "Unified comparison of Baseline, Original Convex LP, Non-Convex SLSQP, and Restored Convex PWL",
    )

    df_orig = conv_res["results_df"]
    df_nc = nonconv_res["results_df"]
    df_rest = rest_res["results_df"]

    fig_all = go.Figure()
    fig_all.add_trace(go.Scatter(x=data.hours, y=data.original_consumption, mode="lines+markers", name="Original Baseline", line=dict(color="#64748B", width=2)))
    fig_all.add_trace(go.Scatter(x=data.hours, y=df_orig["optimized_consumption_kwh"], mode="lines+markers", name="Original Convex LP", line=dict(color="#0D9488", width=2.5, dash="dash")))
    fig_all.add_trace(go.Scatter(x=data.hours, y=df_nc["optimized_consumption_kwh"], mode="lines+markers", name="Non-Convex (SLSQP)", line=dict(color="#E11D48", width=2.5, dash="dot")))
    fig_all.add_trace(go.Scatter(x=data.hours, y=df_rest["optimized_consumption_kwh"], mode="lines+markers", name="Restored Convex (PWL)", line=dict(color="#6D28D9", width=3)))
    fig_all.update_layout(
        title="24-Hour Load Profile Comparison Across All Models",
        xaxis_title="Hour of Day (Europe/Berlin)",
        yaxis_title="Consumption (kWh)",
        xaxis=dict(dtick=1),
        height=460,
    )
    st.plotly_chart(fig_all, use_container_width=True)

    merged_df = pd.DataFrame(
        {
            "Hour": data.hours,
            "Price": data.prices,
            "Tier": data.price_categories,
            "P_min (kWh)": np.round(data.p_min, 4),
            "Baseline (kWh)": np.round(data.original_consumption, 4),
            "Convex LP (kWh)": np.round(df_orig["optimized_consumption_kwh"], 4),
            "Non-Convex (kWh)": np.round(df_nc["optimized_consumption_kwh"], 4),
            "Restored PWL (kWh)": np.round(df_rest["optimized_consumption_kwh"], 4),
        }
    )
    st.dataframe(merged_df, use_container_width=True, hide_index=True)

    st.download_button(
        label="Download Combined 24-Hour Comparison CSV",
        data=merged_df.to_csv(index=False).encode("utf-8"),
        file_name="project4_all_models_comparison.csv",
        mime="text/csv",
    )
