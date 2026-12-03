# Household Energy Consumption Optimization

Optimization, convexity analysis, non-convex modeling, convexity restoration, and visualization for a 24-hour residential electricity consumption profile.

## Project Structure

- `data/processed/`
  - `cleaned_data.csv`: 30,803 hourly meter readings (UTC).
  - `daily_consumption.csv`: 24-hour average/median consumption profile (Europe/Berlin local time, total `6.8354 kWh/day`).
  - `price_data.csv`: 24-hour time-of-use tariff (`0.24`, `0.27`, `0.30`, `0.38` per kWh).
- `src/models/`
  - `mathematical_model.py`: Shared data loading (`EnergyModelData`), bounds derivation (`P_min,t` 10th percentile, `P_max = 0.74 kWh` 95th percentile), and feasibility checks.
  - `convex_model.py`: **Original Convex LP** minimizing $\sum_{t=0}^{23} p_t x_t$ subject to $P_{\min,t} \le x_t \le P_{\max}$ and $\sum_{t=0}^{23} x_t = E_{\text{total}}$.
  - `nonconvex_model.py`: **Non-Convex Model** adding concave pricing ($p_t \sqrt{x_t}$), concave quadratic efficiency ($-\alpha x_t^2$), and bilinear inter-hour coupling ($\beta x_t x_{t+1}$), solved via multi-start SLSQP.
  - `restored_model.py`: **Restored Convex Model** removing non-convex terms and replacing nonlinear pricing with a convex piecewise-linear (PWL) increasing-block tariff $\max_k (s_{t,k} x_t + c_{t,k})$, DCP-compliant and solved globally as an LP.
- `src/analysis/convexity_analysis.py`: Feasibility, Jensen's inequality, and Hessian eigenvalue verification across all three models.
- `src/visualization/plots.py`: Generates `price_profile.png`, `original_model.png`, `nonconvex_model.png`, and `restored_model.png` in `results/graphs/`.
- `main.py`: End-to-end runner executing all models, convexity checks, CSV exports, and plots.

## Running the Project

```bash
python main.py
```

`convex_model.py` and `restored_model.py` automatically use `cvxpy` when installed and fall back to `scipy.optimize.linprog` (HiGHS) otherwise.

## Summary of Results

| Model | Convex? | Objective Value | Base Tariff Bill | Notes |
| --- | --- | --- | --- | --- |
| Original Baseline ($\bar{x}$) | — | `2.0475` | `2.0475` | Historical average daily profile |
| Original Convex LP | Yes | `1.7663` | `1.7663` | `13.73%` cost reduction |
| Non-Convex Model | No | `2.2703` | `1.8438` | Multiple local optima (`2.2703`–`2.3903`), $\lambda_{\min}(H) = -1.6043$ |
| Restored Convex (PWL) | Yes | `1.8993` | `1.8474` | `9.77%` base-bill reduction, global CVXPY (`CLARABEL`) optimum |

