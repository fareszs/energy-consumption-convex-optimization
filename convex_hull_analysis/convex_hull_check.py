from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.spatial import ConvexHull


# ==========================================
# 1. FILE PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = PROJECT_ROOT / "data" / "processed" / "daily_consumption.csv"
PRICE_FILE = PROJECT_ROOT / "data" / "processed" / "price_data.csv"

OUTPUT_DIR = PROJECT_ROOT / "results" / "graphs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. LOAD DATASET
# ==========================================

df = pd.read_csv(DATA_FILE)

print("Dataset columns:", df.columns.tolist())

df = df.dropna(subset=["hour", "average_consumption_kwh"])
df = df.sort_values("hour")

# Each point represents:
# (hour, average consumption)

points = df[
    ["hour", "average_consumption_kwh"]
].to_numpy(dtype=float)

print("Dataset shape:", points.shape)


# ==========================================
# 3. LOAD ELECTRICITY PRICES
# ==========================================

price_df = pd.read_csv(PRICE_FILE)

print("\nPrice data:")
print(price_df.head())

price_df = price_df.sort_values("hour")

prices = price_df["price_per_kwh"].to_numpy(dtype=float)

if len(prices) != 24:
    raise ValueError("Expected exactly 24 hourly prices.")

if len(points) != 24:
    raise ValueError("Expected exactly 24 hourly consumption values.")

print("\nPrices loaded successfully.")


# ==========================================
# 4. CONVEX HULL ANALYSIS
# ==========================================

hull = ConvexHull(points)

print("\n========== CONVEX HULL RESULTS ==========")

print("Number of original points:", len(points))
print("Number of hull vertices:", len(hull.vertices))
print("Convex hull area:", round(hull.volume, 4))

# Plot original dataset
plt.figure(figsize=(10, 7))

plt.scatter(
    points[:, 0],
    points[:, 1],
    color="blue",
    alpha=0.7,
    label="Original Dataset"
)

# Extract convex hull boundary
hull_points = points[hull.vertices]

# Close the polygon
hull_points = np.vstack([
    hull_points,
    hull_points[0]
])

# Draw convex hull
plt.plot(
    hull_points[:, 0],
    hull_points[:, 1],
    color="red",
    linewidth=2,
    label="Convex Hull"
)

plt.fill(
    hull_points[:, 0],
    hull_points[:, 1],
    color="red",
    alpha=0.15
)

plt.xlabel("Hour")
plt.ylabel("Average Consumption (kWh)")

plt.title("Dataset Convexity - Convex Hull")

plt.legend()
plt.grid(alpha=0.3)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "dataset_convex_hull.png",
    dpi=300
)

plt.show()


# ==========================================
# 5. OBJECTIVE FUNCTION
# ==========================================

# Original objective function:
#
# f(x) = sum(p[t] * x[t])
#
# Select two decision variables:
# Hour 8 and Hour 20.

hour_1 = 8
hour_2 = 20

# Average consumption profile
mean_profile = (
    df["average_consumption_kwh"]
    .to_numpy(dtype=float)
)

# Create ranges for the two variables
x1 = np.linspace(
    0,
    mean_profile[hour_1] * 2,
    60
)

x2 = np.linspace(
    0,
    mean_profile[hour_2] * 2,
    60
)

X1, X2 = np.meshgrid(x1, x2)

# Keep the remaining 22 variables fixed
# at their average consumption values.

constant_cost = sum(
    prices[t] * mean_profile[t]
    for t in range(24)
    if t not in [hour_1, hour_2]
)

# Calculate objective function
Z = (
    constant_cost
    + prices[hour_1] * X1
    + prices[hour_2] * X2
)


# ==========================================
# 6. PLOT OBJECTIVE FUNCTION
# ==========================================

fig = plt.figure(figsize=(11, 8))

ax = fig.add_subplot(111, projection="3d")

surface = ax.plot_surface(
    X1,
    X2,
    Z,
    cmap="viridis",
    alpha=0.85,
    edgecolor="none"
)

ax.set_xlabel(f"Hour {hour_1} Consumption (kWh)")
ax.set_ylabel(f"Hour {hour_2} Consumption (kWh)")
ax.set_zlabel("Total Electricity Cost")

ax.set_title("Objective Function: f(x) = p.T @ x")

fig.colorbar(
    surface,
    ax=ax,
    shrink=0.6,
    label="Electricity Cost"
)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "objective_function.png",
    dpi=300
)

plt.show()


# ==========================================
# 7. FINAL RESULTS
# ==========================================

print("\n========== FINAL RESULTS ==========")

print("Objective function is linear: YES")
print("Objective function is convex: YES")

print("Convex hull calculated successfully.")

print("\nGenerated graphs:")
print("1. dataset_convex_hull.png")
print("2. objective_function.png")

print("\nOutput directory:", OUTPUT_DIR)