
import pandas as pd
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
file_path = PROJECT_ROOT / "data" / "raw" / "original_dataset.csv"


df = pd.read_csv(file_path)


column = "DE_KN_residential5_grid_import"


df["utc_timestamp"] = pd.to_datetime(
    df["utc_timestamp"], utc=True
)
df = df.sort_values("utc_timestamp").reset_index(drop=True)

meter = df[["utc_timestamp", column]].copy()

meter["hourly_difference"] = meter[column].diff()

meter["time_difference"] = meter["utc_timestamp"].diff()

consecutive = meter["time_difference"] == pd.Timedelta(hours=1)

valid_differences = meter.loc[
    consecutive & meter[column].notna() &
    meter[column].shift(1).notna(),
    "hourly_difference"
]

print("\n--- RAW METER READINGS ---")
print(meter[column].describe())

print("\n--- FIRST 15 METER READINGS ---")
print(meter[["utc_timestamp", column]].head(15))

print("\n--- CONSECUTIVE HOURLY DIFFERENCES ---")
print(valid_differences.describe())

print("\n--- DIFFERENCE QUALITY ---")
print("Valid hourly differences:", len(valid_differences))
print("Negative differences:", (valid_differences < 0).sum())
print("Zero differences:", (valid_differences == 0).sum())
print("Maximum difference:", valid_differences.max())
print("Minimum difference:", valid_differences.min())

print("\n--- INTERPOLATION INFORMATION ---")
interpolated = df["interpolated"].fillna("")

print(
    "Rows marked as interpolated for Household 5:",
    interpolated.str.contains(
        column, regex=False
    ).sum()
)
