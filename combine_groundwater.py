
import pandas as pd

# Read both datasets
old = pd.read_csv("data/groundwater_1991_2020.csv")
new = pd.read_csv("data/groundwater_2021_2025.csv")

# Combine rows from both datasets
groundwater = pd.concat([old, new], ignore_index=True)

# Remove columns that contain no useful data
groundwater = groundwater.drop(columns=["RL_MSL", "SlNo"])

# Convert acquisition time into datetime
groundwater["Data Acquisition Time"] = pd.to_datetime(
    groundwater["Data Acquisition Time"],
    format="%d-%m-%Y %H:%M",
    errors="coerce"
)

# Sort by date and district
groundwater = groundwater.sort_values(
    ["District", "Data Acquisition Time"]
)

# Check for duplicate station-date records
duplicates = groundwater.duplicated(
    subset=["Station", "Data Acquisition Time"]
).sum()

# Save combined dataset
groundwater.to_csv(
    "data/groundwater_combined.csv",
    index=False
)

print("Combined dataset created!")
print("\nShape:", groundwater.shape)

print("\nDate range:")
print(groundwater["Data Acquisition Time"].min())
print(groundwater["Data Acquisition Time"].max())

print("\nStates:")
print(groundwater["State"].value_counts())

print("\nDistricts:")
print(groundwater["District"].nunique())

print("\nTop districts by number of records:")
print(groundwater["District"].value_counts().head(10))

print("\nUnparsed dates:")
print(groundwater["Data Acquisition Time"].isna().sum())

print("\nDuplicate station-date records:")
print(duplicates)

print("\nFaridabad records:")
print(
    groundwater[
        groundwater["District"].str.strip().str.lower() == "faridabad"
    ].shape
)

print("\nFirst five rows:")
print(groundwater.head())

# Check actual date coverage by year
print("\nRecords by year:")
print(
    groundwater.groupby(
        groundwater["Data Acquisition Time"].dt.year
    ).size()
)

# Inspect duplicate records
duplicate_rows = groundwater[
    groundwater.duplicated(
        subset=["Station", "Data Acquisition Time"],
        keep=False
    )
]

print("\nSample duplicate records:")
print(
    duplicate_rows[
        [
            "Station",
            "District",
            "Data Acquisition Time",
            "Groundwater Level Quarterly Manual (meter)"
        ]
    ].head(15)
)

# Inspect Faridabad coverage
faridabad = groundwater[
    groundwater["District"].str.strip().str.lower() == "faridabad"
]

print("\nFaridabad date range:")
print(faridabad["Data Acquisition Time"].min())
print(faridabad["Data Acquisition Time"].max())

print("\nFaridabad observation stations:")
print(faridabad["Station"].nunique())
print(faridabad["Station"].unique())
# Inspect original date format
raw = pd.read_csv("data/groundwater_1991_2020.csv")

print("\nOriginal date values:")
print(raw["Data Acquisition Time"].head(10).tolist())

# Show duplicate records with complete dates
print("\nDuplicate station-date records:")
print(
    duplicate_rows[
        [
            "Station",
            "District",
            "Data Acquisition Time",
            "Groundwater Level Quarterly Manual (meter)"
        ]
    ].head(10).to_string(index=False)
)