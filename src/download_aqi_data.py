import subprocess
from pathlib import Path

# Project folder
ROOT = Path(__file__).resolve().parents[1]

# AQI output folder
OUTPUT = ROOT / "dataset" / "raw" / "AQI_Data"
OUTPUT.mkdir(parents=True, exist_ok=True)

# Vayuayan executable
VAYUAYAN = Path.home() / "AppData/Local/Python/pythoncore-3.14-64/Scripts/vayuayan.exe"

# Selected cities and years
CITIES = ["Delhi", "Mumbai", "Pune", "Bengaluru", "Nashik"]
YEARS = [2024, 2025, 2026]

# Track download results
successful = []
failed = []

for city in CITIES:
    for year in YEARS:

        output_file = OUTPUT / f"{city}_AQI_{year}.csv"

        # Preserve existing downloads
        if output_file.exists():
            print(f"\nSKIPPED: {city} {year} - File already exists.")
            continue

        command = [
            str(VAYUAYAN),
            "history",
            city.lower(),
            str(year),
            "--standard", "india",
            "--save", str(output_file)
        ]

        print(f"\nDownloading {city} {year}...")

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=180
            )

            if result.returncode == 0 and output_file.exists():
                print(f"SUCCESS: {city} {year}")
                successful.append(f"{city} {year}")
            else:
                print(f"FAILED: {city} {year}")
                print(result.stderr)
                failed.append(f"{city} {year}")

        except subprocess.TimeoutExpired:
            print(f"TIMEOUT: {city} {year}")
            failed.append(f"{city} {year}")

        except Exception as error:
            print(f"ERROR: {error}")
            failed.append(f"{city} {year}")

print("\n" + "=" * 40)
print("AQI DOWNLOAD SUMMARY")
print("=" * 40)

print(f"Successful downloads: {len(successful)}")
print(f"Failed downloads: {len(failed)}")

if successful:
    print("\nSuccessful:")
    for item in successful:
        print("-", item)

if failed:
    print("\nFailed:")
    for item in failed:
        print("-", item)

print("\nAQI download process completed!")
print("Output folder:", OUTPUT)