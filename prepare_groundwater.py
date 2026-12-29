
import pandas as pd

# Load combined groundwater dataset
df = pd.read_csv("data/groundwater_combined.csv")

# Convert dates correctly
df["Data Acquisition Time"] = pd.to_datetime(
    df["Data Acquisition Time"],
    format="%Y-%m-%d %H:%M:%S",
    errors="coerce"
)

# Select Faridabad
faridabad = df[
    df["District"].str.strip().str.lower() == "faridabad"
].copy()

# Keep useful columns
columns = [
    "Station",
    "District",
    "Tehsil",
    "Block",
    "Latitude",
    "Longitude",
    "Data Acquisition Time",
    "Groundwater Level Quarterly Manual (meter)"
]

faridabad = faridabad[columns]

# Sort observations
faridabad = faridabad.sort_values(
    ["Station", "Data Acquisition Time"]
)

# Rename columns for easier use
faridabad = faridabad.rename(columns={
    "Data Acquisition Time": "date",
    "Groundwater Level Quarterly Manual (meter)": "groundwater_level"
})

# Extract year
faridabad["year"] = faridabad["date"].dt.year

# Save Faridabad dataset
faridabad.to_csv(
    "data/faridabad_groundwater.csv",
    index=False
)

# Annual average by station
annual = (
    faridabad.groupby(["Station", "year"])["groundwater_level"]
    .mean()
    .reset_index()
)

annual.to_csv(
    "data/faridabad_groundwater_annual.csv",
    index=False
)

print("Groundwater preparation completed!")
print("\nFaridabad records:", len(faridabad))
print("\nStations:", faridabad["Station"].nunique())
print("\nDate range:")
print(faridabad["date"].min(), "to", faridabad["date"].max())

print("\nAnnual summary:")
print(annual.head(15))
