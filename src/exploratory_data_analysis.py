import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    ROOT / "dataset" / "processed" /
    "Final_Data" / "AirWatch_India_Final_Combined.csv"
)

OUTPUT = ROOT / "reports" / "EDA"
OUTPUT.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(INPUT_FILE)
df["date"] = pd.to_datetime(df["date"])

df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month

POLLUTANTS = ["CO", "NO2", "Ozone", "PM10", "PM2.5", "SO2"]

print("\n========== AIRWATCH INDIA EDA ==========")


# 1. CITY-WISE AQI COMPARISON

city_aqi = df.groupby("city")["aqi"].mean().round(2)
city_aqi = city_aqi.sort_values(ascending=False)

city_aqi.to_csv(OUTPUT / "City_AQI_Comparison.csv")

print("\n1. AVERAGE AQI BY CITY")
print(city_aqi)

plt.figure(figsize=(9, 5))
city_aqi.plot(kind="bar")
plt.title("Average AQI Comparison Across Cities")
plt.xlabel("City")
plt.ylabel("Average AQI")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(OUTPUT / "City_AQI_Comparison.png")
plt.close()


# 2. YEARLY AQI TRENDS

yearly_aqi = df.groupby(
    ["year", "city"]
)["aqi"].mean().round(2).unstack()

yearly_aqi.to_csv(OUTPUT / "Yearly_AQI_Trends.csv")

print("\n2. YEARLY AQI TRENDS")
print(yearly_aqi)

yearly_aqi.plot(figsize=(10, 5), marker="o")
plt.title("Yearly AQI Trends Across Cities")
plt.xlabel("Year")
plt.ylabel("Average AQI")
plt.grid(True)
plt.tight_layout()
plt.savefig(OUTPUT / "Yearly_AQI_Trends.png")
plt.close()


# 3. MONTHLY AQI TRENDS

monthly_aqi = df.groupby(
    ["month", "city"]
)["aqi"].mean().round(2).unstack()

monthly_aqi.to_csv(OUTPUT / "Monthly_AQI_Trends.csv")

print("\n3. MONTHLY AQI TRENDS")
print(monthly_aqi)

monthly_aqi.plot(figsize=(10, 5), marker="o")
plt.title("Monthly AQI Trends Across Cities")
plt.xlabel("Month")
plt.ylabel("Average AQI")
plt.xticks(range(1, 13))
plt.grid(True)
plt.tight_layout()
plt.savefig(OUTPUT / "Monthly_AQI_Trends.png")
plt.close()


# 4. POLLUTANT ANALYSIS

pollutant_summary = df.groupby("city")[POLLUTANTS].mean().round(3)

pollutant_summary.to_csv(OUTPUT / "Pollutant_Analysis.csv")

print("\n4. AVERAGE POLLUTANT LEVELS")
print(pollutant_summary)


# 5. AQI CATEGORY ANALYSIS

category_summary = pd.crosstab(
    df["city"], df["category"]
)

category_summary.to_csv(OUTPUT / "AQI_Category_Analysis.csv")

print("\n5. AQI CATEGORY DISTRIBUTION")
print(category_summary)


# 6. POLLUTANT CORRELATION WITH AQI

correlation = df[POLLUTANTS + ["aqi"]].corr()["aqi"]
correlation = correlation.drop("aqi").round(3)

correlation.to_csv(OUTPUT / "Pollutant_AQI_Correlation.csv")

print("\n6. POLLUTANT CORRELATION WITH AQI")
print(correlation)

plt.figure(figsize=(9, 5))
correlation.sort_values().plot(kind="bar")
plt.title("Correlation Between Pollutants and AQI")
plt.xlabel("Pollutant")
plt.ylabel("Correlation with AQI")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(OUTPUT / "Pollutant_AQI_Correlation.png")
plt.close()


print("\n====================================")
print("AIRWATCH INDIA EDA COMPLETED!")
print("Reports and charts saved in:", OUTPUT)
print("====================================")