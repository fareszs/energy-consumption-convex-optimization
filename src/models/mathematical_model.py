"""Shared mathematical model data, parameters, and feasibility utilities."""

from dataclasses import dataclass
from pathlib import Path
import sys
import numpy as np
import pandas as pd

if str(Path(__file__).resolve().parents[2]) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.data.data_loader import (
    load_daily_profile,
    load_historical_data,
    load_price_data,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = PROJECT_ROOT / "results"


# Immutable container holding all 24-hour prices, bounds, and baseline energy data.
@dataclass(frozen=True)
class EnergyModelData:
    """Container for all parameters of the 24-hour household energy model."""

    hours: np.ndarray
    prices: np.ndarray
    price_categories: list[str]
    original_consumption: np.ndarray
    p_min: np.ndarray
    p_max: float
    e_total: float
    original_cost: float


# Load processed CSVs and compute P_min,t (10th pct), P_max (95th pct), and E_total.
def load_model_data() -> EnergyModelData:
    """Load processed datasets and derive model bounds (P_min,t, P_max, E_total)."""
    historical = load_historical_data()
    daily = load_daily_profile()
    price_df = load_price_data()

    # Convert UTC timestamps to Europe/Berlin local time to align with daily_consumption.csv
    local_hours = (
        historical["utc_timestamp"]
        .dt.tz_convert("Europe/Berlin")
        .dt.hour
    )

    p_min_series = (
        historical.assign(hour=local_hours)
        .groupby("hour")["consumption_kwh"]
        .quantile(0.10)
        .sort_index()
    )

    p_max = float(np.percentile(historical["consumption_kwh"].to_numpy(), 95))
    original_consumption = daily["average_consumption_kwh"].to_numpy(dtype=float)
    prices = price_df["price_per_kwh"].to_numpy(dtype=float)
    e_total = float(original_consumption.sum())
    original_cost = float(np.dot(prices, original_consumption))

    return EnergyModelData(
        hours=daily["hour"].to_numpy(dtype=int),
        prices=prices,
        price_categories=price_df["price_category"].tolist(),
        original_consumption=original_consumption,
        p_min=p_min_series.to_numpy(dtype=float),
        p_max=p_max,
        e_total=e_total,
        original_cost=original_cost,
    )


# Check necessary & sufficient feasibility: sum(P_min,t) <= E_total <= 24 * P_max.
def check_feasibility(data: EnergyModelData) -> dict[str, float | bool]:
    """Verify sum(P_min,t) <= E_total <= T * P_max and P_min,t <= P_max."""
    sum_p_min = float(data.p_min.sum())
    sum_p_max = float(len(data.hours) * data.p_max)
    bounds_valid = bool(np.all(data.p_min <= data.p_max))
    energy_feasible = bool(sum_p_min <= data.e_total <= sum_p_max)

    return {
        "sum_p_min": sum_p_min,
        "e_total": data.e_total,
        "sum_p_max": sum_p_max,
        "bounds_valid": bounds_valid,
        "feasible": bounds_valid and energy_feasible,
    }


# Format optimization results into a standardized 24-row DataFrame for CSV/plots.
def build_results_df(
    data: EnergyModelData,
    x_opt: np.ndarray,
    optimized_hourly_cost: np.ndarray,
    model_name: str,
) -> pd.DataFrame:
    """Create a standardized 24-row results DataFrame for CSV export and plotting."""
    return pd.DataFrame(
        {
            "hour": data.hours,
            "price_per_kwh": data.prices,
            "price_category": data.price_categories,
            "original_consumption_kwh": data.original_consumption,
            "p_min_kwh": data.p_min,
            "p_max_kwh": np.full_like(data.p_min, data.p_max),
            "optimized_consumption_kwh": x_opt,
            "original_cost": data.prices * data.original_consumption,
            "optimized_cost": optimized_hourly_cost,
            "model": model_name,
        }
    )

