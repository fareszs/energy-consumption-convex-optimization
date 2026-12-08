"""Main entry point for the Household Energy Consumption Optimization project."""

from src.analysis.convexity_analysis import run_convexity_analysis
from src.models.convex_model import solve_convex_model
from src.models.mathematical_model import load_model_data
from src.models.nonconvex_model import solve_nonconvex_model
from src.models.restored_model import solve_restored_model
from src.visualization.plots import generate_all_plots

# Main pipeline runner: loads data, solves all 3 models, runs convexity checks, and saves plots.
def main() -> None:
    """Run all models, convexity analysis, and visualizations end-to-end."""
    data = load_model_data()

    print("=== 1. ORIGINAL CONVEX MODEL (LP) ===")
    convex_res = solve_convex_model(data=data, save_results=True)
    print(f"Backend: {convex_res['solver_backend']} | Status: {convex_res['status']}")
    print(
        f"Original Daily Cost: {convex_res['original_cost']:.4f} | "
        f"Optimal Daily Cost: {convex_res['total_cost']:.4f} | "
        f"Savings: {convex_res['savings_pct']:.2f}% | "
        f"Constraints Valid: {convex_res['validation']['all_valid']}"
    )

    print("\n=== 2. NON-CONVEX MODEL ===")
    nonconvex_res = solve_nonconvex_model(data=data, save_results=True)
    print(f"Backend: {nonconvex_res['solver_backend']} | Status: {nonconvex_res['status']}")
    print(
        f"Non-Convex Objective: {nonconvex_res['nonconvex_objective']:.4f} | "
        f"Base Tariff Bill: {nonconvex_res['linear_tariff_bill']:.4f}"
    )

    spread = nonconvex_res["local_optima_found"]
    print(
        f"Multi-Start Optima ({len(spread)} runs): "
        f"min={min(spread):.4f}, max={max(spread):.4f}"
    )

    print("\n=== 3. RESTORED CONVEX MODEL (PWL) ===")
    restored_res = solve_restored_model(data=data, save_results=True)
    print(f"Backend: {restored_res['solver_backend']} | Status: {restored_res['status']}")
    print(
        f"Restored PWL Objective: {restored_res['total_pwl_cost']:.4f} | "
        f"Base Tariff Bill: {restored_res['linear_tariff_bill']:.4f} | "
        f"Savings vs Original: {restored_res['savings_pct']:.2f}%"
    )

    print("\n=== 4. CONVEXITY ANALYSIS ===")
    analysis = run_convexity_analysis(data=data)
    feas = analysis["feasibility"]
    print(
        f"Feasibility: sum(P_min)={feas['sum_p_min']:.4f} <= "
        f"E_total={feas['e_total']:.4f} <= 24*P_max={feas['sum_p_max']:.4f} "
        f"-> {feas['feasible']}"
    )
    print(
        f"Feasible Region Convexity: "
        f"{analysis['feasible_region_convexity']['feasible_set_is_convex']} "
        f"({analysis['feasible_region_convexity']['violations']}/"
        f"{analysis['feasible_region_convexity']['n_trials']} violations)"
    )
    dcp = analysis["dcp"]
    print(
        f"DCP Verification (cvxpy_installed={dcp['cvxpy_installed']}): "
        f"original={dcp['original_is_dcp']}, "
        f"nonconvex={dcp['nonconvex_is_dcp']}, "
        f"restored={dcp['restored_is_dcp']}"
    )

    for key in ("original_convex", "nonconvex", "restored_convex"):
        info = analysis[key]
        j = info["jensen_test"]
        print(
            f"  - {key}: convex={info['is_convex']}, "
            f"hessian_min_eig={info['hessian_min_eigenvalue']:.4f}, "
            f"jensen_violations={j['violations']}/{j['n_trials']}"
        )

    print("\n=== 5. GENERATING VISUALIZATIONS ===")
    plot_paths = generate_all_plots(
        data=data,
        convex_df=convex_res["results_df"],
        nonconvex_df=nonconvex_res["results_df"],
        restored_df=restored_res["results_df"],
    )
    
    for path in plot_paths:
        print(f"  Saved: {path}")


if __name__ == "__main__":
    main()

