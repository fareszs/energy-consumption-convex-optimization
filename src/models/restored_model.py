"""Restored convex energy optimization model using piecewise-linear (PWL) tiered pricing."""

from pathlib import Path
import sys
import cvxpy as cp
import numpy as np

if str(Path(__file__).resolve().parents[2]) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.models.mathematical_model import (
    RESULTS_DIR,
    EnergyModelData,
    build_results_df,
    check_feasibility,
    load_model_data,
)

# Convex piecewise-linear (PWL) increasing-block tariff parameters:
# Breakpoints in kWh/h and corresponding marginal price multipliers
PWL_BREAKPOINTS = (0.30, 0.50)
PWL_MULTIPLIERS = (1.00, 1.25, 1.60)


# Compute slopes and intercepts for continuous convex increasing-block PWL segments.
def compute_pwl_segments(
    prices: np.ndarray,
    breakpoints: tuple[float, ...] = PWL_BREAKPOINTS,
    multipliers: tuple[float, ...] = PWL_MULTIPLIERS,
) -> tuple[np.ndarray, np.ndarray]:
    """Compute slopes s_{t,k} and intercepts c_{t,k} for continuous convex PWL cost.

    Each hourly cost is c_t(x_t) = max_k (s_{t,k} * x_t + c_{t,k}), which is convex
    because slopes are strictly increasing and c_t(x_t) is the pointwise maximum of
    affine functions.
    """
    if len(multipliers) != len(breakpoints) + 1:
        raise ValueError("Need exactly len(breakpoints) + 1 multipliers.")
    if any(multipliers[i] >= multipliers[i + 1] for i in range(len(multipliers) - 1)):
        raise ValueError("Multipliers must be strictly increasing for convexity.")

    n_hours = len(prices)
    n_seg = len(multipliers)
    slopes = np.outer(prices, np.asarray(multipliers, dtype=float))
    intercepts = np.zeros((n_hours, n_seg), dtype=float)

    for k in range(1, n_seg):
        b_k = breakpoints[k - 1]
        # Continuity at x = b_k: s_{k-1}*b_k + c_{k-1} == s_k*b_k + c_k
        intercepts[:, k] = intercepts[:, k - 1] + (slopes[:, k - 1] - slopes[:, k]) * b_k

    return slopes, intercepts


# Evaluate the hourly convex PWL cost as max_k(s_{t,k} * x_t + c_{t,k}).
def restored_pwl_hourly_cost(
    x: np.ndarray,
    prices: np.ndarray,
    breakpoints: tuple[float, ...] = PWL_BREAKPOINTS,
    multipliers: tuple[float, ...] = PWL_MULTIPLIERS,
) -> np.ndarray:
    """Evaluate the convex piecewise-linear cost per hour for a consumption vector x."""
    slopes, intercepts = compute_pwl_segments(prices, breakpoints, multipliers)
    segment_values = slopes * x[:, None] + intercepts
    return np.max(segment_values, axis=1)


# Sum hourly PWL costs to get the total restored convex objective.
def restored_objective(x: np.ndarray, prices: np.ndarray) -> float:
    """Evaluate total restored convex PWL objective."""
    return float(restored_pwl_hourly_cost(x, prices).sum())


# Formulate and solve the DCP-compliant restored PWL model in CVXPY.
def solve_restored_model(
    data: EnergyModelData | None = None,
    save_results: bool = True,
) -> dict:
    """Solve the restored convex PWL model using a vectorized CVXPY formulation."""
    if data is None:
        data = load_model_data()

    feas = check_feasibility(data)
    if not feas["feasible"]:
        raise ValueError(f"Model constraints are infeasible: {feas}")

    n = len(data.hours)
    slopes, intercepts = compute_pwl_segments(data.prices)

    x = cp.Variable(n)
    x_col = cp.reshape(x, (n, 1), order="C")
    pwl_hourly = cp.max(cp.multiply(slopes, x_col) + intercepts, axis=1)
    objective = cp.Minimize(cp.sum(pwl_hourly))
    constraints = [
        x >= data.p_min,
        x <= data.p_max,
        cp.sum(x) == data.e_total,
    ]
    problem = cp.Problem(objective, constraints)
    is_dcp = bool(problem.is_dcp())
    assert is_dcp, "Restored model must satisfy CVXPY DCP rules."

    problem.solve()
    if problem.status not in (cp.OPTIMAL, cp.OPTIMAL_INACCURATE):
        raise RuntimeError(f"CVXPY solve failed with status: {problem.status}")

    x_opt = np.asarray(x.value, dtype=float)
    solver_backend = f"cvxpy ({problem.solver_stats.solver_name})"
    status = str(problem.status)

    hourly_pwl_cost = restored_pwl_hourly_cost(x_opt, data.prices)
    total_pwl_cost = float(hourly_pwl_cost.sum())
    linear_bill = float(np.dot(data.prices, x_opt))
    savings_pct = 100.0 * (data.original_cost - linear_bill) / data.original_cost

    results_df = build_results_df(
        data=data,
        x_opt=x_opt,
        optimized_hourly_cost=hourly_pwl_cost,
        model_name="restored_convex_pwl",
    )
    results_df["linear_tariff_cost"] = data.prices * x_opt

    if save_results:
        out_path = RESULTS_DIR / "restored" / "restored_results.csv"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        results_df.to_csv(out_path, index=False)

    return {
        "results_df": results_df,
        "x_opt": x_opt,
        "total_pwl_cost": total_pwl_cost,
        "linear_tariff_bill": linear_bill,
        "original_cost": data.original_cost,
        "savings_pct": savings_pct,
        "is_dcp": is_dcp,
        "solver_backend": solver_backend,
        "status": status,
    }


if __name__ == "__main__":
    output = solve_restored_model()
    print(f"Solver: {output['solver_backend']} | Status: {output['status']} | DCP: {output['is_dcp']}")
    print(
        f"Restored PWL Objective: {output['total_pwl_cost']:.4f} | "
        f"Base Tariff Bill: {output['linear_tariff_bill']:.4f} | "
        f"Savings vs Original: {output['savings_pct']:.2f}%"
    )
