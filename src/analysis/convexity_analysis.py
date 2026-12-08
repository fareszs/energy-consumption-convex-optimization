"""Analytical and numerical convexity verification for all three optimization models."""

from pathlib import Path
import sys
from typing import Callable
import cvxpy as cp
import numpy as np
from scipy.linalg import eigh_tridiagonal

if str(Path(__file__).resolve().parents[2]) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.models.mathematical_model import (
    EnergyModelData,
    check_feasibility,
    load_model_data,
)
from src.models.nonconvex_model import (
    NONCONVEX_ALPHA,
    NONCONVEX_BETA,
    nonconvex_objective,
)
from src.models.restored_model import compute_pwl_segments, restored_objective


# Check CVXPY DCP compliance (is_dcp()) for original, non-convex, and restored models.
def verify_dcp_rules(data: EnergyModelData) -> dict:
    """Verify CVXPY Disciplined Convex Programming (DCP) compliance for all models."""
    n = len(data.hours)
    x_orig = cp.Variable(n)
    orig_prob = cp.Problem(
        cp.Minimize(data.prices @ x_orig),
        [x_orig >= data.p_min, x_orig <= data.p_max, cp.sum(x_orig) == data.e_total],
    )

    x_nc = cp.Variable(n)
    try:
        nc_prob = cp.Problem(
            cp.Minimize(
                cp.sum(cp.multiply(data.prices, cp.sqrt(x_nc)))
                - NONCONVEX_ALPHA * cp.sum_squares(x_nc)
                + NONCONVEX_BETA * cp.sum(cp.multiply(x_nc[:-1], x_nc[1:]))
            ),
            [x_nc >= data.p_min, x_nc <= data.p_max, cp.sum(x_nc) == data.e_total],
        )
        nonconvex_is_dcp = bool(nc_prob.is_dcp())
    except Exception:
        nonconvex_is_dcp = False

    slopes, intercepts = compute_pwl_segments(data.prices)
    x_rest = cp.Variable(n)
    x_col = cp.reshape(x_rest, (n, 1), order="C")
    pwl_hourly = cp.max(cp.multiply(slopes, x_col) + intercepts, axis=1)
    rest_prob = cp.Problem(
        cp.Minimize(cp.sum(pwl_hourly)),
        [x_rest >= data.p_min, x_rest <= data.p_max, cp.sum(x_rest) == data.e_total],
    )

    return {
        "cvxpy_installed": True,
        "original_is_dcp": bool(orig_prob.is_dcp()),
        "nonconvex_is_dcp": nonconvex_is_dcp,
        "restored_is_dcp": bool(rest_prob.is_dcp()),
        "dcp_explanation": (
            "Disciplined Convex Programming (DCP) verifies convexity syntactically "
            "from atomic curvature (affine/convex/concave) and monotonicity rules."
        ),
    }


# Generate random feasible point pairs (x, y) and weights theta for numerical tests.
def _sample_feasible_pairs(
    data: EnergyModelData,
    n_trials: int = 100,
    seed: int = 123,
) -> list[tuple[np.ndarray, np.ndarray, float]]:
    """Sample feasible point pairs (x, y) and mixing weights theta once for reuse."""
    rng = np.random.default_rng(seed)
    slack_budget = data.e_total - float(data.p_min.sum())
    cap_slack = data.p_max - data.p_min
    n = len(data.hours)

    def _draw() -> np.ndarray:
        for _ in range(200):
            weights = rng.dirichlet(np.ones(n))
            candidate = data.p_min + slack_budget * weights
            if np.all(candidate <= data.p_max + 1e-9):
                return np.clip(candidate, data.p_min, data.p_max)
        return data.p_min + (slack_budget / cap_slack.sum()) * cap_slack

    return [
        (_draw(), _draw(), float(rng.uniform(0.05, 0.95)))
        for _ in range(n_trials)
    ]


# Numerically verify that convex combinations of feasible points remain feasible.
def check_feasible_region_convexity(
    data: EnergyModelData,
    pairs: list[tuple[np.ndarray, np.ndarray, float]] | None = None,
    n_trials: int = 100,
    seed: int = 123,
    tol: float = 1e-8,
) -> dict[str, int | bool]:
    """Verify numerically that convex combinations of feasible points remain feasible."""
    if pairs is None:
        pairs = _sample_feasible_pairs(data, n_trials=n_trials, seed=seed)

    violations = 0
    for x, y, theta in pairs:
        z = theta * x + (1.0 - theta) * y
        in_bounds = bool(np.all(z >= data.p_min - tol) and np.all(z <= data.p_max + tol))
        eq_ok = bool(abs(float(np.sum(z)) - data.e_total) <= tol)
        if not (in_bounds and eq_ok):
            violations += 1
    return {
        "n_trials": len(pairs),
        "violations": violations,
        "feasible_set_is_convex": violations == 0,
    }


# Numerically test Jensen's inequality f(theta*x + (1-theta)*y) <= theta*f(x) + (1-theta)*f(y).
def check_jensens_inequality(
    objective_fn: Callable[[np.ndarray], float],
    data: EnergyModelData,
    pairs: list[tuple[np.ndarray, np.ndarray, float]] | None = None,
    n_trials: int = 100,
    seed: int = 123,
    tol: float = 1e-8,
) -> dict[str, float | int | bool]:
    """Test f(theta*x + (1-theta)*y) <= theta*f(x) + (1-theta)*f(y) on feasible pairs."""
    if pairs is None:
        pairs = _sample_feasible_pairs(data, n_trials=n_trials, seed=seed)

    violations = 0
    max_violation = 0.0
    for x, y, theta in pairs:
        z = theta * x + (1.0 - theta) * y
        gap = objective_fn(z) - (theta * objective_fn(x) + (1.0 - theta) * objective_fn(y))
        if gap > tol:
            violations += 1
            max_violation = max(max_violation, float(gap))

    return {
        "n_trials": len(pairs),
        "violations": violations,
        "max_violation": max_violation,
        "passes_jensen": violations == 0,
    }


# Compute the minimum eigenvalue of the tridiagonal Hessian for the non-convex model.
def nonconvex_hessian_min_eigenvalue(
    x: np.ndarray,
    prices: np.ndarray,
    alpha: float = NONCONVEX_ALPHA,
    beta: float = NONCONVEX_BETA,
) -> float:
    """Compute the minimum eigenvalue of the tridiagonal Hessian of the non-convex objective."""
    x_safe = np.maximum(x, 1e-12)
    diag = -0.25 * prices * (x_safe ** -1.5) - 2.0 * alpha
    off_diag = np.full(len(x) - 1, beta, dtype=float)
    eigvals = eigh_tridiagonal(diag, off_diag, eigvals_only=True)
    return float(np.min(eigvals))


# Run full analytical and numerical convexity audit across all three models.
def run_convexity_analysis(data: EnergyModelData | None = None) -> dict:
    """Run feasibility, Jensen's inequality, DCP, and Hessian checks across all three models."""
    if data is None:
        data = load_model_data()

    feas = check_feasibility(data)
    pairs = _sample_feasible_pairs(data, n_trials=100, seed=123)

    orig_jensen = check_jensens_inequality(
        lambda x: float(np.dot(data.prices, x)), data, pairs=pairs
    )
    nonconv_jensen = check_jensens_inequality(
        lambda x: nonconvex_objective(x, data.prices), data, pairs=pairs
    )
    restored_jensen = check_jensens_inequality(
        lambda x: restored_objective(x, data.prices), data, pairs=pairs
    )

    min_eig_nonconvex = nonconvex_hessian_min_eigenvalue(
        data.original_consumption, data.prices
    )
    dcp_report = verify_dcp_rules(data)
    feasible_convexity = check_feasible_region_convexity(data, pairs=pairs)

    return {
        "feasibility": feas,
        "feasible_region_convexity": feasible_convexity,
        "dcp": dcp_report,
        "convexity_rules": {
            "affine_functions": "p^T x is affine, hence both convex and concave (Hessian = 0 PSD).",
            "sums_of_convex_functions": "Nonnegative sums of convex hourly terms preserve convexity.",
            "convex_inequalities": "x_t >= P_min,t and x_t <= P_max define half-spaces; sum(x_t) = E_total defines a hyperplane; their intersection is a convex polyhedron.",
        },
        "original_convex": {
            "is_convex": orig_jensen["passes_jensen"],
            "hessian_min_eigenvalue": 0.0,
            "jensen_test": orig_jensen,
            "reason": "Linear objective (p^T x) over polyhedral feasible set (box + hyperplane).",
        },
        "nonconvex": {
            "is_convex": nonconv_jensen["passes_jensen"] and min_eig_nonconvex >= -1e-8,
            "hessian_min_eigenvalue": min_eig_nonconvex,
            "jensen_test": nonconv_jensen,
            "reason": (
                "Concave terms (p_t*sqrt(x_t), -alpha*x_t^2) and bilinear coupling "
                "(beta*x_t*x_{t+1}) yield negative Hessian eigenvalues and Jensen violations."
            ),
        },
        "restored_convex": {
            "is_convex": restored_jensen["passes_jensen"],
            "hessian_min_eigenvalue": 0.0,
            "jensen_test": restored_jensen,
            "reason": (
                "Pointwise maximum of affine functions (increasing-block PWL tariff) "
                "over linear constraints; DCP-compliant and convex."
            ),
        },
    }


if __name__ == "__main__":
    report = run_convexity_analysis()
    print("=== CONVEXITY ANALYSIS REPORT ===")
    print("Feasibility:", report["feasibility"])
    print("Feasible Region Convexity:", report["feasible_region_convexity"])
    print("DCP Verification:", report["dcp"])
    print("Convexity Rules:")
    for rule, desc in report["convexity_rules"].items():
        print(f"  - {rule}: {desc}")
    for key in ("original_convex", "nonconvex", "restored_convex"):
        info = report[key]
        j = info["jensen_test"]
        print(
            f"\n[{key}] Convex={info['is_convex']} | "
            f"Hessian min_eig={info['hessian_min_eigenvalue']:.4f} | "
            f"Jensen violations={j['violations']}/{j['n_trials']} "
            f"(max_gap={j['max_violation']:.6f})"
        )
        print("  Reason:", info["reason"])
