from pathlib import Path
import sys
import cvxpy as cp
import numpy as np
from scipy.optimize import minimize

if str(Path(__file__).resolve().parents[2]) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.models.mathematical_model import (RESULTS_DIR, EnergyModelData, build_results_df, check_feasibility, load_model_data)

NONCONVEX_ALPHA = 0.25
NONCONVEX_BETA = 0.08

# this function calculates the objective function of every hour
# Compute hourly non-convex cost terms (sqrt pricing, quadratic efficiency, bilinear coupling).
def nonconvex_hourly_terms(x: np.ndarray, prices: np.ndarray, alpha: float = NONCONVEX_ALPHA, beta: float = NONCONVEX_BETA) -> np.ndarray:
    x_safe = np.maximum(x, 1e-12)
    interaction = np.zeros_like(x_safe)
    interaction[:-1] = beta * x_safe[:-1] * x_safe[1:]
    return prices * np.sqrt(x_safe) - alpha * (x_safe**2) + interaction

# calculating total objective function for all hours (its goal is to minimize that number)
# Sum hourly non-convex terms to evaluate the total scalar objective.
def nonconvex_objective(x: np.ndarray, prices: np.ndarray, alpha: float = NONCONVEX_ALPHA, beta: float = NONCONVEX_BETA):
    return float(nonconvex_hourly_terms(x, prices, alpha=alpha, beta=beta).sum())

# calculating the gradient
# Compute exact analytical gradient of the non-convex objective for SLSQP.
def nonconvex_gradient(x: np.ndarray, prices: np.ndarray, alpha: float = NONCONVEX_ALPHA, beta: float = NONCONVEX_BETA) -> np.ndarray:
    x_safe = np.maximum(x, 1e-12)
    grad = 0.5 * prices / np.sqrt(x_safe) - 2.0 * alpha * x_safe
    # f(x) = beta(x_1 * x_2 + x_2 * x_3 + x_3 * x_4)
    grad[:-1] += beta * x_safe[1:]
    grad[1:] += beta * x_safe[:-1]
    return grad

# prepare initial electricity consumption values that satisfy our constraints before starting optimization
# Project an arbitrary starting point onto the feasible box + sum(x)=E_total set.
def _project_to_feasible_start(x_init: np.ndarray, p_min: np.ndarray, p_max: float, e_total: float) -> np.ndarray:
    x = np.clip(x_init, p_min, p_max)
    for _ in range(20):
        diff = e_total - x.sum() # calculate how much energy is missing or how much excess energy exists
        if abs(diff) < 1e-9:
            break
        if diff > 0:
            headroom = p_max - x
            total_headroom = headroom.sum()
            if total_headroom <= 1e-12:
                break
            x = np.minimum(p_max, x + diff * (headroom / total_headroom))
        else:
            slack = x - p_min
            total_slack = slack.sum()
            if total_slack <= 1e-12:
                break
            x = np.maximum(p_min, x + diff * (slack / total_slack))
    return x

# check whether the mathematical problem follows DCP (Disciplined Convex Programming) rules
# Attempt CVXPY formulation to demonstrate Disciplined Convex Programming (DCP) rejection.
def demonstrate_dcp_rejection(data: EnergyModelData, alpha: float = NONCONVEX_ALPHA, beta: float = NONCONVEX_BETA) -> dict[str, str | bool]:
    n = len(data.hours)
    x = cp.Variable(n)
    try:
        obj_expr = (
            cp.sum(cp.multiply(data.prices, cp.sqrt(x)))
            - alpha * cp.sum_squares(x)
            + beta * cp.sum(cp.multiply(x[:-1], x[1:]))
        )
        prob = cp.Problem(
            cp.Minimize(obj_expr),
            [x >= data.p_min, x <= data.p_max, cp.sum(x) == data.e_total],
        )
        is_dcp = bool(prob.is_dcp())
        reason = "Problem rejected by CVXPY DCP rules (minimizing concave/bilinear terms)."
    except Exception as exc:
        is_dcp = False
        reason = f"CVXPY raised {type(exc).__name__}: {exc}"
    return {"cvxpy_installed": True, "is_dcp": is_dcp, "reason": reason}

# its responsibility is to solve the complete optimization problem
# Run multi-start SLSQP from feasible initializations to capture distinct local optima.
def solve_nonconvex_model(data: EnergyModelData | None = None, alpha: float = NONCONVEX_ALPHA,
            beta: float = NONCONVEX_BETA, n_restarts: int = 8, seed: int = 42, save_results: bool = True) -> dict:
    if data is None:
        data = load_model_data()

    feas = check_feasibility(data)
    if not feas["feasible"]:
        raise ValueError(f"Model constraints are infeasible: {feas}")

    n = len(data.hours)
    bounds = list(zip(data.p_min, np.full(n, data.p_max)))
    eq_constraint = {
        "type": "eq",
        "fun": lambda x: np.sum(x) - data.e_total,
        "jac": lambda x: np.ones(n),
    }

    rng = np.random.default_rng(seed)
    # preparing two initial solutions: based on original consumption. and based on equally distributing energy across all hours
    starts = [
        _project_to_feasible_start(data.original_consumption, data.p_min, data.p_max, data.e_total),
        _project_to_feasible_start(np.full(n, data.e_total / n), data.p_min, data.p_max, data.e_total),
    ]
    # this is a non-convex problem
    for _ in range(max(0, n_restarts - 2)):
        rand_x = rng.uniform(data.p_min, data.p_max)
        starts.append(_project_to_feasible_start(rand_x, data.p_min, data.p_max, data.e_total))

    local_optima = []
    best_res = None

    for x0 in starts:
        res = minimize(
            fun=nonconvex_objective,
            x0=x0,
            args=(data.prices, alpha, beta),
            jac=nonconvex_gradient,
            method="SLSQP",
            bounds=bounds,
            constraints=[eq_constraint],
            options={"ftol": 1e-9, "maxiter": 500},
        )
        if res.success:
            local_optima.append(float(res.fun))
            if best_res is None or res.fun < best_res.fun:
                best_res = res

    if best_res is None:
        raise RuntimeError("SLSQP failed to find a feasible solution from all starting points.")

    x_opt = np.clip(best_res.x, data.p_min, data.p_max)
    hourly_nonconvex_cost = nonconvex_hourly_terms(x_opt, data.prices, alpha=alpha, beta=beta)
    nonconvex_obj_val = float(hourly_nonconvex_cost.sum())
    linear_bill = float(np.dot(data.prices, x_opt))

    results_df = build_results_df(
        data=data,
        x_opt=x_opt,
        optimized_hourly_cost=hourly_nonconvex_cost,
        model_name="nonconvex",
    )
    results_df["linear_tariff_cost"] = data.prices * x_opt

    if save_results:
        out_path = RESULTS_DIR / "nonconvex" / "nonconvex_results.csv"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        results_df.to_csv(out_path, index=False)

    dcp_check = demonstrate_dcp_rejection(data, alpha=alpha, beta=beta)

    return {
        "results_df": results_df,
        "x_opt": x_opt,
        "nonconvex_objective": nonconvex_obj_val,
        "linear_tariff_bill": linear_bill,
        "original_cost": data.original_cost,
        "local_optima_found": local_optima,
        "dcp_rejection": dcp_check,
        "alpha": alpha,
        "beta": beta,
        "solver_backend": "scipy.optimize.minimize (SLSQP multi-start)",
        "status": "local_optimum",
    }


if __name__ == "__main__":
    output = solve_nonconvex_model()
    print(f"Solver: {output['solver_backend']} | Status: {output['status']}")
    print("DCP Check:", output["dcp_rejection"])
    print(
        f"Original Linear Cost: {output['original_cost']:.4f} | "
        f"Non-Convex Objective: {output['nonconvex_objective']:.4f} | "
        f"Non-Convex Base Tariff Bill: {output['linear_tariff_bill']:.4f}")
    print(
        f"Local Optima Spread across {len(output['local_optima_found'])} starts: "
        f"min={min(output['local_optima_found']):.4f}, max={max(output['local_optima_found']):.4f}")
