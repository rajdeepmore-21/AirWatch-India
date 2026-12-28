from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "dataset" / "raw"
CLEAN = ROOT / "dataset" / "cleaned"
CLEAN.mkdir(parents=True, exist_ok=True)

files = list(RAW.glob("*.csv"))
if not files:
    raise SystemExit("No raw CSV files found. Run src/collect_air_quality.py first.")

frames = []
for file in files:
    df = pd.read_csv(file)
    if not df.empty:
        df["source_file"] = file.name
        frames.append(df)

data = pd.concat(frames, ignore_index=True)
data.columns = [c.strip().lower().replace(" ", "_") for c in data.columns]
data = data.drop_duplicates()

for col in ["mean", "min", "max", "value", "n"]:
    if col in data.columns:
        data[col] = pd.to_numeric(data[col], errors="coerce")

data.to_csv(CLEAN / "air_quality_daily_combined.csv", index=False)
print(f"Saved {len(data):,} rows to dataset/cleaned/air_quality_daily_combined.csv")
print("Missing values by column:")
print(data.isna().sum().to_string())
