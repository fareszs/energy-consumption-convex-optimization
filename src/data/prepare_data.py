
import pandas as pd
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_PATH = PROJECT_ROOT / "data" / "raw" / "original_dataset.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Load raw meter readings for Household 5 and sort timestamps chronologically.
df = pd.read_csv(RAW_PATH)

column = "DE_KN_residential5_grid_import"

df["utc_timestamp"] = pd.to_datetime(
    df["utc_timestamp"],
    utc=True
)

df = df.sort_values("utc_timestamp").reset_index(drop=True)

data = df[["utc_timestamp", column, "interpolated"]].copy()

data = data.rename(columns={
    column: "meter_reading_kwh"
})

# Compute hourly consumption via meter diffs and propagate interpolation flags across intervals.
data["is_interpolated"] = (
    data["interpolated"]
    .fillna("")
    .str.contains(column, regex=False)
)

data["time_difference"] = data["utc_timestamp"].diff()

data["consumption_kwh"] = data["meter_reading_kwh"].diff()

data["interval_start_utc"] = data["utc_timestamp"].shift(1)

# Compute hourly consumption via meter diffs and propagate interpolation flags across intervals.
data["is_interpolated"] = (
    data["is_interpolated"]
    | data["is_interpolated"].shift(1, fill_value=False)
)

# Keep only valid 1-hour consecutive intervals with non-negative consumption, then save cleaned_data.csv.
valid_interval = (
    (data["time_difference"] == pd.Timedelta(hours=1))
    & data["meter_reading_kwh"].notna()
    & data["meter_reading_kwh"].shift(1).notna()
)


cleaned = data.loc[valid_interval].copy()

cleaned = cleaned.loc[
    cleaned["consumption_kwh"] >= 0
].copy()

cleaned = cleaned[
    ["interval_start_utc", "consumption_kwh", "is_interpolated"]
].copy()

cleaned = cleaned.rename(columns={
    "interval_start_utc": "utc_timestamp"
})


cleaned.to_csv(
    PROCESSED_DIR / "cleaned_data.csv",
    index=False
)

# Convert UTC timestamps to Europe/Berlin local time and aggregate 24-hour mean/median profile.
local_hours = (
    cleaned["utc_timestamp"]
    .dt.tz_convert("Europe/Berlin")
    .dt.hour
)

daily_profile = (
    cleaned.assign(hour=local_hours)
    .groupby("hour")["consumption_kwh"]
    .agg(["mean", "median", "count"])
    .reset_index()
)

daily_profile = daily_profile.rename(columns={
    "mean": "average_consumption_kwh",
    "median": "median_consumption_kwh",
    "count": "observations"
})

daily_profile.to_csv(
    PROCESSED_DIR / "daily_consumption.csv",
    index=False
)

print("--- DATA PREPARATION COMPLETED ---")
print("Historical hourly records:", len(cleaned))
print("Interpolated intervals:", cleaned["is_interpolated"].sum())
print("Average hourly consumption:", cleaned["consumption_kwh"].mean())
print("Maximum hourly consumption:", cleaned["consumption_kwh"].max())

print("\n--- DAILY PROFILE (GERMAN LOCAL TIME) ---")
print(daily_profile.to_string(index=False))

print("\nFiles saved successfully!")
