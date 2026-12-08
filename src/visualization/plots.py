"""Visualization suite for all three energy optimization models."""

from pathlib import Path
import sys
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
plt.style.use("dark_background")

sns.set_theme(style="whitegrid")

if str(Path(__file__).resolve().parents[2]) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.models.mathematical_model import RESULTS_DIR, EnergyModelData, load_model_data
from src.models.nonconvex_model import NONCONVEX_ALPHA
from src.models.restored_model import PWL_BREAKPOINTS, restored_pwl_hourly_cost

GRAPHS_DIR = RESULTS_DIR / "graphs"


# Plot and save the 24-hour Time-of-Use electricity price bar chart by tier.
def plot_price_profile(data: EnergyModelData, out_dir: Path = GRAPHS_DIR) -> Path:
    """Plot the 24-hour time-of-use electricity tariff colored by tier."""
    out_dir.mkdir(parents=True, exist_ok=True)
    color_map = {
        "off_peak": "#2a9d8f",
        "mid_peak": "#e9c46a",
        "peak": "#e76f51",
    }
    colors = [color_map.get(cat, "#457b9d") for cat in data.price_categories]

    fig, ax = plt.subplots(figsize=(10, 4.8))
    bars = ax.bar(data.hours, data.prices, color=colors, edgecolor="#264653", linewidth=0.7)
    ax.set_xlabel("Hour of Day (Europe/Berlin)")
    ax.set_ylabel("Price per kWh")
    ax.set_title("Hourly Time-of-Use Electricity Price Profile")
    ax.set_xticks(data.hours)
    ax.set_ylim(0, max(data.prices) * 1.18)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    for bar, price in zip(bars, data.prices):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.008,
            f"{price:.2f}",
            ha="center",
            va="bottom",
            fontsize=8,
        )

    handles = [
        plt.Rectangle((0, 0), 1, 1, color=color_map["off_peak"], label="off_peak (0.24 / 0.27)"),
        plt.Rectangle((0, 0), 1, 1, color=color_map["mid_peak"], label="mid_peak (0.30)"),
        plt.Rectangle((0, 0), 1, 1, color=color_map["peak"], label="peak (0.38)"),
    ]
    ax.legend(handles=handles, loc="upper left", frameon=True)
    fig.tight_layout()

    out_path = out_dir / "price_profile.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


# Plot original vs. convex LP optimal load profiles and hourly cost comparison.
def plot_original_model(
    data: EnergyModelData,
    convex_df: pd.DataFrame,
    out_dir: Path = GRAPHS_DIR,
) -> Path:
    """Visualize Original vs. Optimized Convex LP load profile and hourly costs."""
    out_dir.mkdir(parents=True, exist_ok=True)
    hours = data.hours
    x_orig = data.original_consumption
    x_opt = convex_df["optimized_consumption_kwh"].to_numpy()
    orig_cost = convex_df["original_cost"].to_numpy()
    opt_cost = convex_df["optimized_cost"].to_numpy()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.2))

    ax1.plot(hours, x_orig, marker="o", linewidth=2, label="Original Profile", color="#457b9d")
    ax1.plot(hours, x_opt, marker="s", linewidth=2, label="Convex LP Optimal", color="#2a9d8f")
    ax1.fill_between(
        hours,
        data.p_min,
        data.p_max,
        color="#a8dadc",
        alpha=0.25,
        label="Feasible Band [P_min,t, P_max]",
    )
    ax1.axhline(data.p_max, color="#e76f51", linestyle="--", linewidth=1.2, label=f"P_max = {data.p_max:.2f}")
    ax1.set_xlabel("Hour of Day (Europe/Berlin)")
    ax1.set_ylabel("Consumption (kWh)")
    ax1.set_title("Original vs. Convex LP Hourly Load Profile")
    ax1.set_xticks(hours)
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(fontsize=8.5)

    width = 0.4
    ax2.bar(hours - width / 2, orig_cost, width=width, label=f"Original ({orig_cost.sum():.4f})", color="#457b9d")
    ax2.bar(hours + width / 2, opt_cost, width=width, label=f"Convex LP ({opt_cost.sum():.4f})", color="#2a9d8f")
    ax2.set_xlabel("Hour of Day (Europe/Berlin)")
    ax2.set_ylabel("Hourly Electricity Cost")
    savings = 100.0 * (orig_cost.sum() - opt_cost.sum()) / orig_cost.sum()
    ax2.set_title(f"Hourly Cost Comparison (Savings: {savings:.1f}%)")
    ax2.set_xticks(hours)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    ax2.legend(fontsize=9)

    fig.tight_layout()
    out_path = out_dir / "original_model.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


# Plot non-convex vs. convex LP load profiles and the concave cost curve.
def plot_nonconvex_model(
    data: EnergyModelData,
    convex_df: pd.DataFrame,
    nonconvex_df: pd.DataFrame,
    out_dir: Path = GRAPHS_DIR,
) -> Path:
    """Visualize Non-Convex load profile and concave cost-vs-consumption curve."""
    out_dir.mkdir(parents=True, exist_ok=True)
    hours = data.hours
    x_conv = convex_df["optimized_consumption_kwh"].to_numpy()
    x_nonconv = nonconvex_df["optimized_consumption_kwh"].to_numpy()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.2))

    ax1.plot(hours, data.original_consumption, marker="o", alpha=0.7, label="Original Profile", color="#457b9d")
    ax1.plot(hours, x_conv, marker="s", linestyle="--", label="Original Convex LP", color="#2a9d8f")
    ax1.plot(hours, x_nonconv, marker="^", linewidth=2, label="Non-Convex Solution", color="#e76f51")
    ax1.set_xlabel("Hour of Day (Europe/Berlin)")
    ax1.set_ylabel("Consumption (kWh)")
    ax1.set_title("Non-Convex vs. Convex LP Hourly Load Profile")
    ax1.set_xticks(hours)
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(fontsize=8.5)

    # Single-hour cost vs consumption curve at peak price (0.38) showing non-convexity
    x_grid = np.linspace(0.05, data.p_max, 200)
    p_ref = float(np.max(data.prices))
    linear_curve = p_ref * x_grid
    nonconv_curve = p_ref * np.sqrt(x_grid) - NONCONVEX_ALPHA * (x_grid**2)

    ax2.plot(x_grid, linear_curve, linewidth=2, label="Linear (Convex): p*x", color="#2a9d8f")
    ax2.plot(
        x_grid,
        nonconv_curve,
        linewidth=2,
        label=f"Non-Convex: p*sqrt(x) - {NONCONVEX_ALPHA}*x^2",
        color="#e76f51",
    )
    ax2.set_xlabel("Hourly Consumption x_t (kWh)")
    ax2.set_ylabel("Hourly Cost Term (at peak price 0.38)")
    ax2.set_title("Cost vs. Consumption: Linear vs. Non-Convex")
    ax2.grid(True, linestyle="--", alpha=0.4)
    ax2.legend(fontsize=8.5)

    fig.tight_layout()
    out_path = out_dir / "nonconvex_model.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


# Plot load profiles and single-hour cost curves across all three models.
def plot_restored_model(
    data: EnergyModelData,
    convex_df: pd.DataFrame,
    nonconvex_df: pd.DataFrame,
    restored_df: pd.DataFrame,
    out_dir: Path = GRAPHS_DIR,
) -> Path:
    """Visualize Restored Convex PWL model and compare all three models."""
    out_dir.mkdir(parents=True, exist_ok=True)
    hours = data.hours

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.2))

    ax1.plot(hours, data.original_consumption, marker="o", alpha=0.6, label="Original Profile", color="#457b9d")
    ax1.plot(
        hours,
        convex_df["optimized_consumption_kwh"].to_numpy(),
        marker="s",
        linestyle="--",
        label="Original Convex LP",
        color="#2a9d8f",
    )
    ax1.plot(
        hours,
        nonconvex_df["optimized_consumption_kwh"].to_numpy(),
        marker="^",
        linestyle=":",
        label="Non-Convex",
        color="#e76f51",
    )
    ax1.plot(
        hours,
        restored_df["optimized_consumption_kwh"].to_numpy(),
        marker="D",
        linewidth=2,
        label="Restored Convex (PWL)",
        color="#6a4c93",
    )
    ax1.set_xlabel("Hour of Day (Europe/Berlin)")
    ax1.set_ylabel("Consumption (kWh)")
    ax1.set_title("Load Profile Comparison Across All Three Models")
    ax1.set_xticks(hours)
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(fontsize=8.5)

    # Single-hour cost curve comparison at peak price (0.38)
    x_grid = np.linspace(0.05, data.p_max, 200)
    p_ref = float(np.max(data.prices))
    linear_curve = p_ref * x_grid
    nonconv_curve = p_ref * np.sqrt(x_grid) - NONCONVEX_ALPHA * (x_grid**2)
    pwl_curve = restored_pwl_hourly_cost(x_grid, np.full_like(x_grid, p_ref))

    ax2.plot(x_grid, linear_curve, linestyle="--", linewidth=1.8, label="Original Linear (Convex)", color="#2a9d8f")
    ax2.plot(x_grid, nonconv_curve, linestyle=":", linewidth=1.8, label="Non-Convex (Concave)", color="#e76f51")
    ax2.plot(x_grid, pwl_curve, linewidth=2.2, label="Restored PWL (Convex)", color="#6a4c93")
    for bp in PWL_BREAKPOINTS:
        ax2.axvline(bp, color="#6a4c93", linestyle="--", alpha=0.35)
    ax2.set_xlabel("Hourly Consumption x_t (kWh)")
    ax2.set_ylabel("Hourly Cost Term (at peak price 0.38)")
    ax2.set_title("Convexity Restoration: Piecewise-Linear Tiered Cost")
    ax2.grid(True, linestyle="--", alpha=0.4)
    ax2.legend(fontsize=8.5)

    fig.tight_layout()
    out_path = out_dir / "restored_model.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


# Generate and save all four analytical plots from DataFrames or saved CSVs.
def generate_all_plots(
    data: EnergyModelData | None = None,
    convex_df: pd.DataFrame | None = None,
    nonconvex_df: pd.DataFrame | None = None,
    restored_df: pd.DataFrame | None = None,
) -> list[Path]:
    """Generate all four model & price visualizations from results DataFrames or CSVs."""
    if data is None:
        data = load_model_data()
    if convex_df is None:
        convex_df = pd.read_csv(RESULTS_DIR / "original" / "convex_results.csv")
    if nonconvex_df is None:
        nonconvex_df = pd.read_csv(RESULTS_DIR / "nonconvex" / "nonconvex_results.csv")
    if restored_df is None:
        restored_df = pd.read_csv(RESULTS_DIR / "restored" / "restored_results.csv")

    return [
        plot_price_profile(data),
        plot_original_model(data, convex_df),
        plot_nonconvex_model(data, convex_df, nonconvex_df),
        plot_restored_model(data, convex_df, nonconvex_df, restored_df),
    ]


if __name__ == "__main__":
    paths = generate_all_plots()
    for p in paths:
        print("Saved:", p)

