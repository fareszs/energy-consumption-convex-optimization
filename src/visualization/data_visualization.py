
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
plt.style.use("dark_background")

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "data" / "processed"
OUTPUT_PATH = PROJECT_ROOT / "results" / "graphs"

OUTPUT_PATH.mkdir(parents=True, exist_ok=True)


# Load processed 24-hour daily profile and full historical consumption CSVs.
daily = pd.read_csv(DATA_PATH / "daily_consumption.csv")
historical = pd.read_csv(DATA_PATH / "cleaned_data.csv")
historical["utc_timestamp"] = pd.to_datetime(
    historical["utc_timestamp"],
    utc=True
)
# Plot and save the 24-hour average household consumption profile.
plt.figure(figsize=(10, 5))

plt.plot(
    daily["hour"],
    daily["average_consumption_kwh"],
    marker="o"
)

plt.xlabel("Hour of Day (UTC)")
plt.ylabel("Average Consumption (kWh)")
plt.title("Average Household Consumption by Hour")
plt.xticks(range(24))
plt.grid(True)

plt.savefig(OUTPUT_PATH / "consumption_profile.png")
plt.show()

# Plot and save the full multi-year historical hourly consumption time series.
plt.figure(figsize=(12, 5))

plt.plot(
    historical["utc_timestamp"],
    historical["consumption_kwh"],
    linewidth=0.5
)

plt.xlabel("Date")
plt.ylabel("Hourly Consumption (kWh)")
plt.title("Historical Household Electricity Consumption")
plt.grid(True)

plt.savefig(OUTPUT_PATH / "historical_consumption.png")
plt.show()

print("Graphs saved successfully!")
