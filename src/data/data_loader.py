
import pandas as pd
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

HISTORICAL_FILE = PROCESSED_DIR / "cleaned_data.csv"
DAILY_PROFILE_FILE = PROCESSED_DIR / "daily_consumption.csv"


# Load the cleaned 30,803-row hourly consumption CSV and validate required columns.
def load_historical_data():
    if not HISTORICAL_FILE.exists():
        raise FileNotFoundError(
            f"Historical data file not found: {HISTORICAL_FILE}"
        )

    df = pd.read_csv(HISTORICAL_FILE)

    required_columns = [
        "utc_timestamp",
        "consumption_kwh",
        "is_interpolated"
    ]

    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns in historical data: {missing}")

    df["utc_timestamp"] = pd.to_datetime(
        df["utc_timestamp"],
        utc=True
    )

    return df


# Load the 24-hour aggregated daily consumption profile (mean & median per hour).
def load_daily_profile():
    if not DAILY_PROFILE_FILE.exists():
        raise FileNotFoundError(
            f"Daily profile file not found: {DAILY_PROFILE_FILE}"
        )

    df = pd.read_csv(DAILY_PROFILE_FILE)

    required_columns = [
        "hour",
        "average_consumption_kwh",
        "median_consumption_kwh",
        "observations"
    ]

    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns in daily profile: {missing}")

    if len(df) != 24:
        raise ValueError(
            f"Expected 24 hourly records, but found {len(df)}"
        )

    return df

# Load the 24-hour Time-of-Use electricity tariff and validate prices and hour ordering.
def load_price_data():
    price_file = PROCESSED_DIR / "price_data.csv"

    if not price_file.exists():
        raise FileNotFoundError(
            f"Price data file not found: {price_file}"
        )

    df = pd.read_csv(price_file)

    required_columns = [
        "hour",
        "price_per_kwh",
        "price_category"
    ]

    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns in price data: {missing}")

    if len(df) != 24:
        raise ValueError(
            f"Expected 24 hourly prices, but found {len(df)}"
        )

    if df["hour"].tolist() != list(range(24)):
        raise ValueError("Price data must contain hours 0 through 23 in order")

    if df["price_per_kwh"].isna().any() or (df["price_per_kwh"] < 0).any():
        raise ValueError("Prices must be present and non-negative")

    return df
