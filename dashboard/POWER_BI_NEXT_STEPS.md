# Power BI dashboard – next phase

After data collection and cleaning:
1. Open Power BI Desktop.
2. Select **Get data → Text/CSV**.
3. Import `dataset/cleaned/air_quality_daily_combined.csv`.
4. Check data types, especially date/time and numeric columns.
5. Build visuals only for fields actually present in the downloaded data:
   - KPI: average daily PM2.5 (clearly label units)
   - Line chart: daily/monthly pollutant trend
   - Bar chart: city comparison
   - Slicers: city, pollutant, date
6. Do not call a pollutant concentration an AQI score. Add official AQI only after sourcing and validating a separate official AQI dataset.
