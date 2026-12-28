# AirWatch India 🌍
### Historical Air Quality Data Analysis (2024–2026)

AirWatch India is a data analytics project that studies and compares air quality across five major Indian cities using historical air pollution and AQI data.

The project focuses on data collection, cleaning, analysis, visualization and presenting useful insights through a Power BI dashboard.

## 📍 Cities Covered

- Pune
- Mumbai
- Delhi
- Bengaluru
- Nashik

## 📅 Project Details

- **Data Period:** 1 January 2024 – 8 November 2026
- **Total Records:** 5,210
- **Cities Covered:** 5
- **Final Dataset Columns:** 11

## 📊 Data Used

The project includes the following air pollution measurements:

- CO – Carbon Monoxide
- NO2 – Nitrogen Dioxide
- Ozone
- PM10 – Particulate Matter
- PM2.5 – Fine Particulate Matter
- SO2 – Sulphur Dioxide

It also includes daily AQI values and their corresponding categories.

## 📂 Data Sources

**1. Pollutant Data**
- XKDR India Air Quality Database
- Website: https://airquality.xkdr.org/

**2. AQI Data**
- Historical AQI records published through CPCB's monitoring data.
- Collected using the Vayuayan tool.

Note: XKDR pollutant measurements and published AQI values are separate datasets. They were combined using city and date.

## 🛠️ Tools & Technologies

- Python
- Pandas
- NumPy
- Matplotlib
- Power BI
- Microsoft Excel / CSV

## ⚙️ Project Workflow

1. **Data Collection:** Collected historical pollutant and AQI data for five cities.
2. **Data Cleaning:** Checked missing values, duplicate records and invalid dates.
3. **Data Integration:** Combined pollutant measurements and AQI data using city and date.
4. **Data Validation:** Checked the final dataset for missing values and duplicate records.
5. **Exploratory Data Analysis:** Studied city-wise AQI, yearly trends, monthly patterns and pollutant relationships.
6. **Dashboard Development:** Created an interactive Power BI dashboard to present the results.

## 📈 Key Findings

- Delhi recorded the highest average AQI of approximately **195.23**.
- Bengaluru recorded the lowest average AQI of approximately **76.76**.
- Delhi also had the highest average PM10 and PM2.5 levels among the five cities.
- AQI levels were generally higher during winter and lower during the monsoon months.
- PM10, PM2.5 and NO2 showed the strongest correlation with AQI in the combined dataset.
- Delhi recorded the highest number of Very Poor and Severe AQI days.

## 📊 Power BI Dashboard

An interactive Power BI dashboard was created to explore:

- Average, highest and lowest AQI.
- City-wise AQI comparison.
- Monthly AQI trends.
- Pollutant-level comparison.
- AQI category distribution.
- City and year filters.

Dashboard file: `dashboard/AirWatch_India_Dashboard.pbix`

## ⚠️ Data Limitations

- The analysis covers data available up to 8 November 2026.
- The year 2026 is incomplete, so yearly comparisons should be interpreted carefully.
- 15 August 2026 is excluded because pollutant data was unavailable for that date.
- One missing SO2 value in Pune was estimated using time-based interpolation and flagged.
- The project uses data from separate sources, so differences in collection and reporting methods may affect comparisons.
- Correlation does not necessarily mean causation.

## 📁 Project Structure

```text
AirWatch-India/
│
├── dataset/
│   ├── raw/
│   ├── cleaned/
│   └── processed/
│       └── Final_Data/
│
├── src/
│   ├── clean_city_datasets.py
│   ├── merge_aqi_pollutants.py
│   ├── validate_final_data.py
│   └── exploratory_data_analysis.py
│
├── reports/
│   ├── EDA/
│   └── Final_Insights.md
│
├── dashboard/
│   └── AirWatch_India_Dashboard.pbix
│
└── README.md
```

## 🎯 Project Objective

The main objective of AirWatch India is to understand air quality patterns across different Indian cities, identify pollution trends and present meaningful findings using data analytics and visualization.

This project was developed as a beginner-level Data Analytics portfolio project using real-world air quality data.

---
**Created as a Data Analytics Portfolio Project | 2026**