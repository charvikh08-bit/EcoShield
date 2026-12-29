
import pandas as pd

# Load historical rainfall dataset
df = pd.read_csv("data/historical_rainfall.csv")

# Convert date column
df["date"] = pd.to_datetime(df["date"], errors="coerce")

# Filter Faridabad
faridabad = df[
    (df["state_name"].str.strip().str.upper() == "HARYANA") &
    (df["district_name"].str.strip().str.upper() == "FARIDABAD")
].copy()

# Sort records by date
faridabad = faridabad.sort_values("date")

# Keep only required columns
faridabad = faridabad[["date", "actual", "normal"]].copy()

# Extract year and month
faridabad["year"] = faridabad["date"].dt.year
faridabad["month"] = faridabad["date"].dt.month

# Save cleaned dataset
faridabad.to_csv(
    "data/faridabad_rainfall_cleaned.csv",
    index=False
)

# Display results
print("Cleaned dataset created!")

print("\nDataset shape:")
print(faridabad.shape)

print("\nFirst five rows:")
print(faridabad.head())

print("\nMissing values:")
print(faridabad.isnull().sum())

print("\nDate range:")
print(faridabad["date"].min(), "to", faridabad["date"].max())
# Monthly rainfall analysis

monthly_rainfall = faridabad.groupby("month")["actual"].mean()

print("\n--- Average Rainfall by Month ---")
print(monthly_rainfall)
# Year-wise rainfall analysis

yearly_rainfall = faridabad.groupby("year")["actual"].sum()

print("\n--- Total Rainfall by Year ---")
print(yearly_rainfall)
# Highest rainfall days

highest_rainfall = faridabad.nlargest(10, "actual")[
    ["date", "actual", "normal"]
]

print("\n--- Top 10 Highest Rainfall Days ---")
print(highest_rainfall)
# Classify rainfall intensity

def classify_rainfall(rainfall):
    if pd.isna(rainfall):
        return "Unknown"
    elif rainfall < 15:
        return "Low"
    elif rainfall < 30:
        return "Moderate"
    elif rainfall < 50:
        return "High"
    else:
        return "Very High"


faridabad["rainfall_category"] = faridabad["actual"].apply(
    classify_rainfall
)

print("\n--- Rainfall Category Distribution ---")
print(faridabad["rainfall_category"].value_counts())

print("\n--- Highest Rainfall Events with Categories ---")
print(
    faridabad.nlargest(10, "actual")[
        ["date", "actual", "normal", "rainfall_category"]
    ]
)

# Save updated dataset
faridabad.to_csv(
    "data/faridabad_rainfall_cleaned.csv",
    index=False
)
# Save monthly rainfall summary

monthly_summary = (
    faridabad.groupby("month")["actual"]
    .mean()
    .reset_index()
)

monthly_summary.columns = ["month", "average_rainfall"]

monthly_summary.to_csv(
    "data/monthly_rainfall_summary.csv",
    index=False
)

print("\nMonthly rainfall summary saved successfully!")
print(monthly_summary)
# Previous-day rainfall analysis

faridabad = faridabad.sort_values("date").copy()

faridabad["previous_day_rainfall"] = (
    faridabad["actual"].shift(1)
)

faridabad["previous_3_days_rainfall"] = (
    faridabad["actual"]
    .shift(1)
    .rolling(3, min_periods=3)
    .sum()
)

# Check whether the previous three calendar days are consecutive
date_gaps = faridabad["date"].diff().dt.days

valid_previous_days = date_gaps.eq(1)

faridabad["previous_day_rainfall"] = (
    faridabad["previous_day_rainfall"].where(valid_previous_days)
)

faridabad["previous_3_days_rainfall"] = (
    faridabad["previous_3_days_rainfall"].where(
        valid_previous_days &
        valid_previous_days.shift(1).fillna(False) &
        valid_previous_days.shift(2).fillna(False)
    )
)

print("\n--- Rainfall with Previous-Day Values ---")
print(
    faridabad[
        ["date", "actual", "previous_day_rainfall",
         "previous_3_days_rainfall"]
    ].head(10)
)
# Previous 7 days rainfall features

faridabad["previous_7_days_total"] = (
    faridabad["actual"]
    .shift(1)
    .rolling(7, min_periods=7)
    .sum()
)

faridabad["previous_7_days_average"] = (
    faridabad["actual"]
    .shift(1)
    .rolling(7, min_periods=7)
    .mean()
)

# Validate continuity and completeness of previous 7 days

valid_day = (
    faridabad["date"].diff().eq(pd.Timedelta(days=1)) &
    faridabad["actual"].notna()
)

valid_previous_7 = (
    valid_day.shift(1)
    .rolling(7, min_periods=7)
    .sum()
    .eq(7)
)

faridabad["previous_7_days_total"] = (
    faridabad["previous_7_days_total"].where(valid_previous_7)
)

faridabad["previous_7_days_average"] = (
    faridabad["previous_7_days_average"].where(valid_previous_7)
)

print("\n--- Seven-Day Rainfall Features ---")

print(
    faridabad[
        ["date", "actual", "previous_7_days_total",
         "previous_7_days_average"]
    ].head(12)
)
# Prepare dataset for machine learning

model_data = faridabad[
    [
        "date",
        "month",
        "previous_day_rainfall",
        "previous_3_days_rainfall",
        "previous_7_days_total",
        "previous_7_days_average",
        "actual"
    ]
].copy()

# Remove rows with missing values
model_data = model_data.dropna()

print("\n--- ML Dataset ---")
print("Dataset shape:", model_data.shape)

print("\nFirst five rows:")
print(model_data.head())

print("\nMissing values:")
print(model_data.isnull().sum())

# Save model dataset
model_data.to_csv(
    "data/rainfall_model_data.csv",
    index=False
)

print("\nML dataset saved successfully!")
# Chronological train-test split

model_data = model_data.sort_values("date")

split_date = "2022-01-01"

train_data = model_data[
    model_data["date"] < split_date
]

test_data = model_data[
    model_data["date"] >= split_date
]

print("\n--- Train-Test Split ---")

print("Training records:", len(train_data))
print("Testing records:", len(test_data))

print("\nTraining date range:")
print(train_data["date"].min(), "to", train_data["date"].max())

print("\nTesting date range:")
print(test_data["date"].min(), "to", test_data["date"].max())
print("\n--- Checking 2024 Data ---")

print("Last 10 original records:")
print(faridabad[["date", "actual"]].tail(10))

print("\nRecords after 20 March 2024:")
print(
    faridabad[faridabad["date"] > "2024-03-20"][
        ["date", "actual"]
    ].head(15)
)

print("\nMissing actual values after 20 March:")
print(
    faridabad[
        (faridabad["date"] > "2024-03-20") &
        (faridabad["actual"].isna())
    ].shape[0]
)
import matplotlib.pyplot as plt

# Monthly average rainfall
monthly_rainfall = (
    faridabad.groupby("month")["actual"]
    .mean()
)

plt.figure(figsize=(10, 5))
monthly_rainfall.plot(kind="bar")

plt.title("Average Daily Rainfall by Month - Faridabad")
plt.xlabel("Month")
plt.ylabel("Average Rainfall (mm)")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("data/monthly_rainfall.png")
# plt.show()


# Yearly total rainfall
yearly_rainfall = (
    faridabad.groupby("year")["actual"]
    .sum()
)

plt.figure(figsize=(12, 5))
yearly_rainfall.plot(kind="line", marker="o")

plt.title("Annual Rainfall - Faridabad")
plt.xlabel("Year")
plt.ylabel("Total Rainfall (mm)")
plt.tight_layout()
plt.savefig("data/yearly_rainfall.png")
# plt.show()
# Calculate historical average rainfall for each month

monthly_baseline = (
    faridabad.groupby("month")["actual"]
    .mean()
)


# Add historical average to each daily record

faridabad["historical_monthly_average"] = (
    faridabad["month"].map(monthly_baseline)
)

# Calculate rainfall anomaly

faridabad["rainfall_anomaly"] = (
    faridabad["actual"] -
    faridabad["historical_monthly_average"]
)

print("\n--- Rainfall Anomaly Analysis ---")

print(
    faridabad[
        ["date", "actual", "historical_monthly_average",
         "rainfall_anomaly"]
    ].head(15)
)
# Calculate monthly standard deviation

monthly_std = (
    faridabad.groupby("month")["actual"]
    .std()
)

# Add monthly standard deviation to each record

faridabad["historical_monthly_std"] = (
    faridabad["month"].map(monthly_std)
)

# Calculate standardised rainfall anomaly (Z-score)

faridabad["rainfall_z_score"] = (
    faridabad["actual"] -
    faridabad["historical_monthly_average"]
) / faridabad["historical_monthly_std"].replace(0, float("nan"))

print("\n--- Standardised Rainfall Anomaly ---")

print(
    faridabad[
        ["date", "actual", "historical_monthly_average",
         "historical_monthly_std", "rainfall_z_score"]
    ].tail(20)
)
# Identify unusually high rainfall events

anomaly_events = faridabad[
    faridabad["rainfall_z_score"] >= 2
][
    [
        "date",
        "actual",
        "historical_monthly_average",
        "historical_monthly_std",
        "rainfall_z_score"
    ]
].copy()

# Sort by highest Z-score
anomaly_events = anomaly_events.sort_values(
    "rainfall_z_score",
    ascending=False
)

print("\n--- Top 15 Unusual Rainfall Events ---")

print(
    anomaly_events[
        [
            "date",
            "actual",
            "historical_monthly_average",
            "historical_monthly_std",
            "rainfall_z_score"
        ]
    ].head(15).to_string(index=False)
)
# Save anomaly events
anomaly_events.to_csv(
    "data/rainfall_anomaly_events.csv",
    index=False
)

print("\nAnomaly events saved successfully!")
print("Total unusual events:", len(anomaly_events))