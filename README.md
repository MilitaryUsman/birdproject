# Bird Species Observation Analysis

## Setup Instructions

1. Install dependencies:
   pip install streamlit pandas plotly openpyxl

2. Place both Excel files in this folder:
   - Bird_Monitoring_Data_GRASSLAND.XLSX
   - Bird_Monitoring_Data_FOREST.XLSX

3. Run data preparation (first time only):
   python data_prep.py

4. Run the Streamlit app:
   streamlit run app.py

## Project Structure
- app.py              → Main Streamlit dashboard (8 pages)
- data_prep.py        → Data cleaning + DB creation
- bird_observations.db → SQLite database (auto-created)
- bird_cleaned.csv    → Cleaned dataset
- requirements.txt    → Python dependencies

## Dashboard Pages
1. Overview           - KPIs + top species + habitat split
2. Temporal Analysis  - Season, month, time of day patterns  
3. Spatial Analysis   - Park-wise diversity + heatmaps
4. Species Analysis   - Diversity, sex ratio, ID methods
5. Environmental      - Temperature, humidity, sky, wind
6. Distance & Behavior - Flyover, interval, distance patterns
7. Observer Trends    - Observer bias + visit patterns
8. Conservation       - Watchlist + stewardship species
