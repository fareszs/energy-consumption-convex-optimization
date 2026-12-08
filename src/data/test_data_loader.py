from data_loader import (
    load_historical_data,
    load_daily_profile,
    load_price_data
)


# Verify historical data loading and print sample rows and shape.
# Test 1: Historical data
historical = load_historical_data()

print("\n--- HISTORICAL DATA ---")
print(historical.head())
print("\nShape:", historical.shape)
print("\nColumns:", historical.columns.tolist())


# Verify 24-hour daily profile loading.
# Test 2: Daily profile
daily = load_daily_profile()

print("\n--- DAILY PROFILE ---")
print(daily.head(24))
print("\nShape:", daily.shape)
print("\nColumns:", daily.columns.tolist())


# Verify 24-hour tariff loading and run price sanity assertions.
prices = load_price_data()

print("\n--- PRICE DATA ---")
print(prices.to_string(index=False))

print("\nShape:", prices.shape)
print("Average price:", prices["price_per_kwh"].mean())
print("Minimum price:", prices["price_per_kwh"].min())
print("Maximum price:", prices["price_per_kwh"].max())

assert len(prices) == 24
assert prices["price_per_kwh"].notna().all()
assert (prices["price_per_kwh"] >= 0).all()

print("\nAll price tests passed!")


# Assert expected row counts and non-null, non-negative consumption values.
# Basic checks
assert len(historical) == 30803
assert len(daily) == 24

assert historical["consumption_kwh"].notna().all()
assert (historical["consumption_kwh"] >= 0).all()

print("\nAll tests passed!")
