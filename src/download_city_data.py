import requests
import pandas as pd
from pathlib import Path
from getpass import getpass
from io import StringIO

API_KEY = getpass("aqi_vQjpdS9qv-1Mi_ynOu8MFMrIU8DFWxDYUtPJb3Jwojo ")

URL = "https://airquality.xkdr.org/v1/measurements"

CITIES = ["Delhi", "Mumbai", "Pune", "Bengaluru", "Nashik"]

POLLUTANTS = [
    "PM2.5", "PM10", "NO2", "SO2", "CO", "Ozone"
]

START_DATE = "2024-01-01"
END_DATE = "2026-12-26"

OUTPUT = Path("dataset/cleaned")
OUTPUT.mkdir(parents=True, exist_ok=True)

headers = {
    "Authorization": f"Bearer {API_KEY}"
}

# Generate monthly date ranges
months = pd.date_range(
    start=START_DATE,
    end=END_DATE,
    freq="MS"
)

for city in CITIES:

    print(f"\nDownloading {city}...")

    city_data = []

    for month in months:

        start = month.strftime("%Y-%m-%d")
        end = (month + pd.offsets.MonthEnd(0)).strftime("%Y-%m-%d")

        if end > END_DATE:
            end = END_DATE

        params = [
            ("city", city),
            ("start", start),
            ("end", end),
            ("agg", "daily"),
            ("format", "csv")
        ]

        for pollutant in POLLUTANTS:
            params.append(("parameter", pollutant))

        try:
            response = requests.get(
                URL,
                headers=headers,
                params=params,
                timeout=100
            )

            if response.status_code != 200:
                print(
                    f"Error for {city} {start}: "
                    f"{response.status_code} - {response.text[:300]}"
                )
                continue

            if not response.text.strip():
                continue

            df = pd.read_csv(StringIO(response.text))

            if not df.empty:
                city_data.append(df)

            print(f"  Completed: {start}")

        except Exception as error:
            print(f"  Failed: {start} - {error}")

    if not city_data:
        print(f"No data downloaded for {city}")
        continue

    data = pd.concat(city_data, ignore_index=True)

    print("Combining pollutant data...")

    # Identify the API date column
    date_column = "period_start"

    if date_column not in data.columns:
        print("Unexpected columns:", list(data.columns))
        continue

    if "parameter_name" not in data.columns or "mean" not in data.columns:
        print("Unexpected response structure:", list(data.columns))
        continue

    data["date"] = pd.to_datetime(data[date_column]).dt.date

    # Convert pollutant rows into columns
    final = data.pivot_table(
        index="date",
        columns="parameter_name",
        values="mean",
        aggfunc="mean"
    ).reset_index()

    final.insert(1, "city", city)

    filename = OUTPUT / f"{city}_Pollutants.csv"

    final.to_csv(filename, index=False)

    print(f"Saved successfully: {filename}")

print("\nDOWNLOAD PROCESS FINISHED!")