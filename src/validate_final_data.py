import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

FILE = (
    ROOT / "dataset" / "processed" /
    "Final_Data" / "AirWatch_India_Final_Combined.csv"
)

df = pd.read_csv(FILE)

df["date"] = pd.to_datetime(df["date"], errors="coerce")

print("\n========== AIRWATCH INDIA VALIDATION ==========\n")

# 1. Dataset overview
print("Total Records:", len(df))
print("Total Cities:", df["city"].nunique())
print("Cities:", sorted(df["city"].unique()))

# 2. Date range
print("\nDate Range:")
print("Start:", df["date"].min())
print("End:", df["date"].max())

# 3. Check excluded date
excluded_date = pd.Timestamp("2026-08-15")

print("\n15 August 2026 Records:",
      (df["date"] == excluded_date).sum())

# 4. Duplicate check
duplicates = df.duplicated(
    subset=["city", "date"]
).sum()

print("\nDuplicate City-Date Records:", duplicates)

# 5. Missing values
print("\nMissing Values:")
print(df.isnull().sum())

# 6. AQI summary
print("\nAQI Summary:")
print(df["aqi"].describe())

# 7. Records per city
print("\nRecords Per City:")
print(df.groupby("city").size())

# 8. Check required columns
required_columns = [
    "date", "city", "CO", "NO2",
    "Ozone", "PM10", "PM2.5", "SO2",
    "aqi", "category"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

print("\nMissing Required Columns:", missing_columns)

print("\n========== VALIDATION COMPLETED ==========")