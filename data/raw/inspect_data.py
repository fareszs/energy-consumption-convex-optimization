
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

file_path = PROJECT_ROOT / "data" / "raw" / "original_dataset.csv"


df = pd.read_csv(file_path)

household_columns = [
    col for col in df.columns
    if "residential" in col and "grid_import" in col
]

print("\n--- COMPLETE DATASET ---")
print("Shape:", df.shape)

print("\n--- TIME RANGE ---")
df["utc_timestamp"] = pd.to_datetime(
    df["utc_timestamp"], utc=True
)
print("Start:", df["utc_timestamp"].min())
print("End:", df["utc_timestamp"].max())

print("\n--- HOUSEHOLD DATA QUALITY ---")

for col in household_columns:
    series = df[col]

    print(f"\n{col}")
    print("Available values:", series.notna().sum())
    print("Missing values:", series.isna().sum())
    print("Missing percentage:",
          round(series.isna().mean() * 100, 2), "%")
    print("Zero values:", (series == 0).sum())
    print("Minimum:", series.min())
    print("Maximum:", series.max())
    print("Average:", series.mean())

print("\n--- INTERPOLATION COLUMN ---")
print(df["interpolated"].value_counts(dropna=False))
