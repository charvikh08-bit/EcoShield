import pandas as pd

# --------------------------------
# 1. Load datasets
# --------------------------------

rainfall = pd.read_csv("data/rainfall_anomaly_events.csv")
groundwater = pd.read_csv("data/faridabad_groundwater_annual.csv")

# --------------------------------
# 2. Analyse rainfall anomalies
# --------------------------------

rainfall["date"] = pd.to_datetime(rainfall["date"], errors="coerce")
rainfall["year"] = rainfall["date"].dt.year

# Use the common period 2020–2022
recent_rainfall = rainfall[
    rainfall["year"].between(2020, 2022)
]

rainfall_anomaly_count = len(recent_rainfall)

# --------------------------------
# 3. Analyse groundwater trends
# --------------------------------

recent_groundwater = groundwater[
    groundwater["year"].between(2020, 2022)
].copy()

# Sort observations chronologically
recent_groundwater = recent_groundwater.sort_values(
    ["Station", "year"]
)

# Compare each station's first and last available readings
station_changes = recent_groundwater.groupby("Station").agg(
    first_level=("groundwater_level", "first"),
    last_level=("groundwater_level", "last"),
    first_year=("year", "first"),
    last_year=("year", "last")
)

# Calculate change in groundwater depth
station_changes["change"] = (
    station_changes["last_level"] -
    station_changes["first_level"]
)

# Positive change means the water table became deeper
station_changes = station_changes[
    station_changes["first_year"] < station_changes["last_year"]
]

total_stations = len(station_changes)

if total_stations > 0:
    worsening_stations = (
        station_changes["change"] > 0
    ).sum()

    worsening_percentage = (
        worsening_stations / total_stations
    ) * 100
else:
    worsening_stations = 0
    worsening_percentage = 0

# --------------------------------
# 4. Generate environmental indicators
# --------------------------------

if rainfall_anomaly_count >= 3:
    rainfall_status = "Elevated unusual rainfall activity"
else:
    rainfall_status = "No elevated unusual rainfall activity"

if worsening_percentage >= 60:
    groundwater_status = "Widespread increase in groundwater depth"
elif worsening_percentage > 0:
    groundwater_status = "Mixed groundwater depth trends"
else:
    groundwater_status = "No widespread increase in groundwater depth"

# Simple prototype classification
if rainfall_anomaly_count >= 3 and worsening_percentage >= 60:
    overall_status = "High monitoring priority"
elif rainfall_anomaly_count >= 3 or worsening_percentage >= 60:
    overall_status = "Moderate monitoring priority"
else:
    overall_status = "Lower monitoring priority"

# --------------------------------
# 5. Display results
# --------------------------------

print("\n========== ECOSHIELD ENVIRONMENTAL ASSESSMENT ==========")

print("\nAnalysis period: 2020–2022")

print("\nRAINFALL INDICATOR")
print("Unusual rainfall events:", rainfall_anomaly_count)
print("Status:", rainfall_status)

print("\nGROUNDWATER INDICATOR")
print("Stations analysed:", total_stations)
print("Stations with increasing groundwater depth:", worsening_stations)
print("Percentage of stations:", round(worsening_percentage, 2), "%")
print("Status:", groundwater_status)

print("\nOVERALL ASSESSMENT")
print("Monitoring priority:", overall_status)

print("\n========================================================")
print("Note: This is a prototype assessment, not an official")
print("environmental warning or validated risk prediction.")