
import pandas as pd
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "price_data.csv"

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

# Build the 24-hour Time-of-Use (ToU) electricity price schedule (off_peak, mid_peak, peak).
prices = []

for hour in range(24):
    if 0 <= hour <= 6:
        price = 0.24
        category = "off_peak"

    elif 7 <= hour <= 10:
        price = 0.30
        category = "mid_peak"

    elif 11 <= hour <= 16:
        price = 0.27
        category = "off_peak"

    elif 17 <= hour <= 21:
        price = 0.38
        category = "peak"

    else:
        price = 0.27
        category = "off_peak"

    prices.append({
        "hour": hour,
        "price_per_kwh": price,
        "price_category": category
    })


# Convert the tariff schedule to a DataFrame and export it to data/processed/price_data.csv.
price_df = pd.DataFrame(prices)

price_df.to_csv(OUTPUT_PATH, index=False)

print("--- PRICE DATA CREATED ---")
print(price_df.to_string(index=False))

print("\nAverage price:", price_df["price_per_kwh"].mean())
print("Minimum price:", price_df["price_per_kwh"].min())
print("Maximum price:", price_df["price_per_kwh"].max())
print("\nSaved to:", OUTPUT_PATH)
