import os
import calendar
from pathlib import Path
from datetime import date
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("AQI_API_KEY")
BASE_URL = "https://airquality.xkdr.org"
CITIES = ["Pune", "Mumbai", "Delhi", "Bengaluru", "Nashik"]
POLLUTANTS = ["PM2.5", "PM10", "NO2", "SO2", "CO", "Ozone"]
START_YEAR, START_MONTH = 2024, 1
END_DATE = date(2026, 12, 25)

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "dataset" / "raw"
REPORT_DIR = ROOT / "reports"
RAW_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

if not API_KEY or API_KEY == "PASTE_YOUR_API_KEY_HERE":
    raise SystemExit("API key missing. Copy .env.example to .env and add your key.")

HEADERS = {"Authorization": f"Bearer {API_KEY}"}

def get_json(endpoint, params=None):
    response = requests.get(
        f"{BASE_URL}{endpoint}", headers=HEADERS, params=params, timeout=90
    )
    response.raise_for_status()
    return response.json()

def main():
    print("Checking dataset coverage...")
    stations_response = get_json("/v1/stations", {"format": "json"})
    stations = stations_response.get("stations", stations_response)
    if isinstance(stations, dict):
        stations = stations.get("data", [])
    station_df = pd.DataFrame(stations)

    if station_df.empty:
        raise SystemExit("The API returned no station records. Check the API response/docs.")

    # Keep the five requested cities and export station-level coverage.
    city_col = next((c for c in ["city_name", "city"] if c in station_df.columns), None)
    if city_col is None:
        station_df.to_csv(REPORT_DIR / "all_stations_api_response.csv", index=False)
        raise SystemExit("Could not identify city column. Saved API response for inspection.")

    station_df["_city_lower"] = station_df[city_col].astype(str).str.strip().str.lower()
    coverage = station_df[station_df["_city_lower"].isin([c.lower() for c in CITIES])].copy()
    coverage.drop(columns=["_city_lower"], inplace=True)
    coverage.to_csv(REPORT_DIR / "station_coverage.csv", index=False)

    found = sorted(coverage[city_col].dropna().astype(str).unique().tolist())
    print("Cities found in station registry:", ", ".join(found) if found else "None")
    missing = [c for c in CITIES if c.lower() not in set(x.lower() for x in found)]
    if missing:
        print("No exact city-name match in station registry for:", ", ".join(missing))
        print("These cities will be skipped; inspect reports/station_coverage.csv.")

    # Download monthly daily aggregates so each request stays manageable.
    all_city_names = {c.lower(): c for c in found}
    for city in CITIES:
        api_city = next((x for x in found if x.lower() == city.lower()), None)
        if not api_city:
            continue
        for pollutant in POLLUTANTS:
            frames = []
            year, month = START_YEAR, START_MONTH
            while (year, month) <= (END_DATE.year, END_DATE.month):
                last_day = calendar.monthrange(year, month)[1]
                end_day = min(last_day, END_DATE.day) if (year, month) == (END_DATE.year, END_DATE.month) else last_day
                start = f"{year}-{month:02d}-01"
                end = f"{year}-{month:02d}-{end_day:02d}"
                params = {
                    "city": api_city, "parameter": pollutant,
                    "start": start, "end": end,
                    "agg": "daily", "format": "csv"
                }
                try:
                    r = requests.get(f"{BASE_URL}/v1/measurements",
                                     headers=HEADERS, params=params, timeout=90)
                    if r.status_code == 503:
                        print(f"No published data: {city} {pollutant} {start}")
                    else:
                        r.raise_for_status()
                        if r.text.strip():
                            from io import StringIO
                            part = pd.read_csv(StringIO(r.text))
                            if not part.empty:
                                part["requested_city"] = city
                                frames.append(part)
                except requests.RequestException as exc:
                    print(f"Request failed for {city}, {pollutant}, {start}: {exc}")
                month += 1
                if month == 13:
                    month, year = 1, year + 1

            if frames:
                result = pd.concat(frames, ignore_index=True).drop_duplicates()
                out = RAW_DIR / f"{city.lower()}_{pollutant.replace('.', '').replace(' ', '_').lower()}_daily_2024_2026.csv"
                result.to_csv(out, index=False)
                print(f"Saved {len(result):,} rows: {out.relative_to(ROOT)}")
            else:
                print(f"No records returned for {city} / {pollutant}")

    print("\\nCollection finished. Review station_coverage.csv and raw CSV files.")
    print("Remember: pollutant readings are not official AQI values.")

if __name__ == "__main__":
    main()
