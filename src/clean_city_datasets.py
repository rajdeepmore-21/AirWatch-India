import pandas as pd
from pathlib import Path

# Project folders
ROOT = Path(__file__).resolve().parents[1]

INPUT = ROOT / "dataset" / "cleaned"
OUTPUT = ROOT / "dataset" / "processed"

OUTPUT.mkdir(parents=True, exist_ok=True)

# Project date range
START_DATE = "2024-01-01"
END_DATE = "2026-11-08"

# Pollutant columns
POLLUTANTS = ["CO", "NO2", "Ozone", "PM10", "PM2.5", "SO2"]

# Find city files
files = list(INPUT.glob("*_Pollutants.csv"))

if not files:
    raise SystemExit("No city CSV files found!")

cleaned_data = []
quality_reports = []

for file in files:

    print(f"\nProcessing {file.name}...")

    df = pd.read_csv(file)

    original_rows = len(df)

    # Standardize column names
    df.columns = [c.strip() for c in df.columns]

    # Convert dates
    df["date"] = pd.to_datetime(
        df["date"], errors="coerce"
    )

    # Standardize city names
    df["city"] = df["city"].astype("string").str.strip()

    # Convert pollutant columns to numeric
    for col in POLLUTANTS:
        if col not in df.columns:
            df[col] = pd.NA

        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    # Remove records with invalid dates
    invalid_dates = int(df["date"].isna().sum())

    df = df.dropna(subset=["date"])

    # Keep common date range
    df = df[
        (df["date"] >= START_DATE) &
        (df["date"] <= END_DATE)
    ].copy()

    # Sort records
    df = df.sort_values("date").reset_index(drop=True)

    # Remove exact duplicate rows
    duplicate_rows = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    # Create imputation flag
    df["SO2_imputed"] = False

    # Fill only Pune's missing SO2 value on 27 July 2025
    if file.stem.lower() == "pune_pollutants":

        target_date = pd.Timestamp("2025-07-27")

        mask = (
            (df["date"] == target_date) &
            (df["SO2"].isna())
        )

        if mask.any():

            so2_series = df.set_index("date")["SO2"]

            interpolated = so2_series.interpolate(
                method="time",
                limit_area="inside"
            )

            estimated_value = interpolated.loc[target_date]

            if pd.notna(estimated_value):

                df.loc[mask, "SO2"] = estimated_value
                df.loc[mask, "SO2_imputed"] = True

                print(
                    "Pune SO2 value estimated successfully:",
                    estimated_value
                )

            else:
                print("Pune SO2 value could not be estimated.")

    # Data quality checks
    report = {
        "City": file.stem.replace("_Pollutants", ""),
        "Original Records": original_rows,
        "Cleaned Records": len(df),
        "Start Date": df["date"].min(),
        "End Date": df["date"].max(),
        "Invalid Dates Removed": invalid_dates,
        "Duplicate Rows Removed": duplicate_rows,
        "SO2 Values Imputed": int(df["SO2_imputed"].sum())
    }

    for col in POLLUTANTS:

        report[f"Missing {col}"] = int(df[col].isna().sum())

        report[f"Zero {col}"] = int((df[col] == 0).sum())

        report[f"Negative {col}"] = int((df[col] < 0).sum())

    quality_reports.append(report)

    # Save cleaned city dataset
    output_file = OUTPUT / file.name

    df.to_csv(output_file, index=False)

    cleaned_data.append(df)

    print(f"Saved: {output_file.name}")
    print(f"Records: {len(df)}")


# Combine all five city datasets
combined = pd.concat(cleaned_data, ignore_index=True)

combined = combined.sort_values(
    ["date", "city"]
).reset_index(drop=True)

combined.to_csv(
    OUTPUT / "AirWatch_India_Combined.csv",
    index=False
)

# Save data quality report
report_df = pd.DataFrame(quality_reports)

report_df.to_csv(
    OUTPUT / "Data_Quality_Report.csv",
    index=False
)

print("\n====================================")
print("AIRWATCH INDIA CLEANING COMPLETED!")
print("====================================")

print("Total records:", len(combined))

print("Total cities:", combined["city"].nunique())

print("\nFiles saved in dataset/processed/")
print("1. Five cleaned city CSV files")
print("2. AirWatch_India_Combined.csv")
print("3. Data_Quality_Report.csv")