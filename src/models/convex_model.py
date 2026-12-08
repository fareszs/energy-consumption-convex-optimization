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

# Verify post-solve that x_opt satisfies min/max bounds and daily energy balance.
def validate_solution(
    x_opt: np.ndarray,
    data: EnergyModelData,
    tol: float = 1e-6,
) -> dict[str, float | bool]:
    
    """Validate that the optimal solution satisfies all model constraints."""

    min_slack = float(np.min(x_opt - data.p_min))
    max_slack = float(np.min(data.p_max - x_opt))
    energy_error = float(abs(np.sum(x_opt) - data.e_total))

    min_bound_ok = bool(min_slack >= -tol)
    max_bound_ok = bool(max_slack >= -tol)
    energy_balance_ok = bool(energy_error <= tol)

    return {
        "min_bound_ok": min_bound_ok,
        "max_bound_ok": max_bound_ok,
        "energy_balance_ok": energy_balance_ok,
        "min_slack": min_slack,
        "max_slack": max_slack,
        "energy_error": energy_error,
        "all_valid": min_bound_ok and max_bound_ok and energy_balance_ok,
    }

# Build and solve the original convex LP in CVXPY, then export results to CSV.
def solve_convex_model(
    data: EnergyModelData | None = None,
    save_results: bool = True,
) -> dict:
    
    """Solve the original convex LP: min sum(p_t * x_t) s.t. bounds and total energy."""

    if data is None:
        data = load_model_data()

    feas = check_feasibility(data)
    if not feas["feasible"]:
        raise ValueError(f"Model constraints are infeasible: {feas}")

    n = len(data.hours)
    x = cp.Variable(n)
    constraints = [
        x >= data.p_min,
        x <= data.p_max,
        cp.sum(x) == data.e_total,
    ]
    problem = cp.Problem(cp.Minimize(data.prices @ x), constraints)
    is_dcp = bool(problem.is_dcp())
    assert is_dcp, "Original model must satisfy CVXPY DCP rules."

    problem.solve()
    if problem.status not in (cp.OPTIMAL, cp.OPTIMAL_INACCURATE):
        raise RuntimeError(f"CVXPY solve failed with status: {problem.status}")

    x_opt = np.asarray(x.value, dtype=float)
    solver_backend = f"cvxpy ({problem.solver_stats.solver_name})"
    status = str(problem.status)

    hourly_cost = data.prices * x_opt
    total_cost = float(hourly_cost.sum())
    savings_pct = 100.0 * (data.original_cost - total_cost) / data.original_cost
    validation = validate_solution(x_opt, data)

    results_df = build_results_df(
        data=data,
        x_opt=x_opt,
        optimized_hourly_cost=hourly_cost,
        model_name="original_convex",
    )

    if save_results:
        out_path = RESULTS_DIR / "original" / "convex_results.csv"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        results_df.to_csv(out_path, index=False)

    return {
        "results_df": results_df,
        "x_opt": x_opt,
        "total_cost": total_cost,
        "original_cost": data.original_cost,
        "savings_pct": savings_pct,
        "validation": validation,
        "is_dcp": is_dcp,
        "solver_backend": solver_backend,
        "status": status,
    }

if __name__ == "__main__":
    output = solve_convex_model()
    print(f"Solver: {output['solver_backend']} | Status: {output['status']} | DCP: {output['is_dcp']}")
    print(
        f"Original Cost: {output['original_cost']:.4f} | "
        f"Optimal Cost: {output['total_cost']:.4f} | "
        f"Savings: {output['savings_pct']:.2f}%"
    )

    print("Constraint Validation:", output["validation"])
    df = output["results_df"].copy()
    df["delta_kwh"] = df["optimized_consumption_kwh"] - df["original_consumption_kwh"]
    print("\n--- HOURLY CONSUMPTION & COST COMPARISON ---")
    print(
        df[
            [
                "hour",
                "price_per_kwh",
                "original_consumption_kwh",
                "optimized_consumption_kwh",
                "delta_kwh",
                "original_cost",
                "optimized_cost",
            ]
        ].to_string(index=False)
    )