import pandas as pd
from pathlib import Path

# Project directory
ROOT = Path(__file__).resolve().parents[1]

# Input folders
AQI_FOLDER = ROOT / "dataset" / "raw" / "AQI_Data"
POLLUTANT_FOLDER = ROOT / "dataset" / "processed"

# Output folder
OUTPUT = ROOT / "dataset" / "processed" / "Final_Data"
OUTPUT.mkdir(parents=True, exist_ok=True)

# Project settings
CITIES = ["Delhi", "Mumbai", "Pune", "Bengaluru", "Nashik"]

START_DATE = "2024-01-01"
END_DATE = "2026-11-08"

# Date missing from all pollutant datasets
EXCLUDED_DATE = pd.Timestamp("2026-08-15")

all_city_data = []
quality_report = []

for city in CITIES:

    print(f"\nProcessing {city}...")

    # 1. Load pollutant dataset
    pollutant_file = POLLUTANT_FOLDER / f"{city}_Pollutants.csv"

    if not pollutant_file.exists():
        raise FileNotFoundError(
            f"Missing pollutant file: {pollutant_file}"
        )

    pollutants = pd.read_csv(pollutant_file)

    pollutants["date"] = pd.to_datetime(
        pollutants["date"], errors="coerce"
    )

    pollutants["city"] = (
        pollutants["city"].astype(str).str.strip()
    )

    pollutants = pollutants.dropna(subset=["date"])

    pollutants = pollutants[
        (pollutants["date"] >= START_DATE) &
        (pollutants["date"] <= END_DATE) &
        (pollutants["date"] != EXCLUDED_DATE)
    ].copy()

    # 2. Load and combine yearly AQI files
    yearly_aqi = []

    for year in [2024, 2025, 2026]:

        aqi_file = AQI_FOLDER / f"{city}_AQI_{year}.csv"

        if not aqi_file.exists():
            raise FileNotFoundError(
                f"Missing AQI file: {aqi_file}"
            )

        yearly_data = pd.read_csv(aqi_file)

        yearly_data["date"] = pd.to_datetime(
            yearly_data["date"], errors="coerce"
        )

        yearly_data["aqi"] = pd.to_numeric(
            yearly_data["aqi"], errors="coerce"
        )

        yearly_data["city"] = city

        yearly_aqi.append(yearly_data)

    # Combine 2024, 2025 and 2026
    aqi = pd.concat(yearly_aqi, ignore_index=True)

    # 3. Apply common date range and remove 15 August 2026
    aqi = aqi.dropna(subset=["date"])

    aqi = aqi[
        (aqi["date"] >= START_DATE) &
        (aqi["date"] <= END_DATE) &
        (aqi["date"] != EXCLUDED_DATE)
    ].copy()

    # 4. Check duplicate AQI dates
    duplicate_aqi = aqi.duplicated(
        subset=["city", "date"], keep=False
    )

    if duplicate_aqi.any():
        raise ValueError(
            f"Duplicate AQI dates found for {city}. "
            "Check the source files before merging."
        )

    # 5. Save combined AQI city file
    aqi_file_output = OUTPUT / f"{city}_AQI_Combined.csv"
    aqi.to_csv(aqi_file_output, index=False)

    # 6. Merge AQI with pollutant data
    final = pd.merge(
        pollutants,
        aqi,
        on=["date", "city"],
        how="left",
        validate="one_to_one",
        suffixes=("", "_aqi")
    )
    # Remove empty dominant pollutant column
    final = final.drop(columns=["dominant_pollutant"], errors="ignore")

    # 7. Save final city dataset
    final_file = OUTPUT / f"{city}_Final_Data.csv"
    final.to_csv(final_file, index=False)

    all_city_data.append(final)

    # 8. Data quality report
    quality_report.append({
        "City": city,
        "Pollutant Records": len(pollutants),
        "AQI Records": len(aqi),
        "Final Records": len(final),
        "Matched AQI Records": int(final["aqi"].notna().sum()),
        "Missing AQI Records": int(final["aqi"].isna().sum()),
        "Duplicate Final Dates": int(
            final.duplicated(["city", "date"]).sum()
        ),
        "15 Aug 2026 Present": bool(
            (final["date"] == EXCLUDED_DATE).any()
        )
    })

    print(f"Completed: {city}")
    print(f"Final records: {len(final)}")
    print(f"AQI matches: {final['aqi'].notna().sum()}")

# 9. Combine all five cities
if not all_city_data:
    raise SystemExit("No city datasets were successfully processed.")

combined = pd.concat(all_city_data, ignore_index=True)

combined = combined.sort_values(
    ["city", "date"]
).reset_index(drop=True)

combined.to_csv(
    OUTPUT / "AirWatch_India_Final_Combined.csv",
    index=False
)

# 10. Save data quality report
report = pd.DataFrame(quality_report)

report.to_csv(
    OUTPUT / "AQI_Pollutant_Merge_Report.csv",
    index=False
)

# 11. Final summary
print("\n" + "=" * 50)
print("AIRWATCH INDIA DATA INTEGRATION COMPLETED")
print("=" * 50)

print("Total records:", len(combined))
print("Total cities:", combined["city"].nunique())
print("Excluded date:", EXCLUDED_DATE.date())
print("Output folder:", OUTPUT)

print("\nDATA QUALITY REPORT:")
print(report.to_string(index=False))

print("\nAll files have been saved successfully!")