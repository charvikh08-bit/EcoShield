import pandas as pd
import joblib
from sklearn.linear_model import LinearRegression

# Create an illustrative dataset
data = pd.DataFrame({
    "year": [2016, 2017, 2018, 2019, 2020,
             2021, 2022, 2023, 2024, 2025],

    "extraction_index": [120, 135, 140, 155, 160,
                         175, 190, 205, 220, 240],

    "availability_index": [1000, 970, 950, 920, 890,
                           850, 810, 760, 710, 650]
})

# Save dataset
data.to_csv("data/extraction.csv", index=False)

# Prepare input
X = data[["year"]]

# Train extraction trend model
extraction_model = LinearRegression()
extraction_model.fit(X, data["extraction_index"])

# Train availability trend model
availability_model = LinearRegression()
availability_model.fit(X, data["availability_index"])

# Project illustrative 2026 values
future_year = pd.DataFrame({"year": [2026]})

extraction_prediction = extraction_model.predict(future_year)[0]
availability_prediction = availability_model.predict(future_year)[0]

# Display results
print("RESOURCE EXTRACTION ANALYSIS")
print("-----------------------------")

print("Extraction trend:", extraction_model.coef_[0])
print("Availability trend:", availability_model.coef_[0])

print("Extraction model R2:", extraction_model.score(
    X, data["extraction_index"]
))

print("Availability model R2:", availability_model.score(
    X, data["availability_index"]
))

print("\nILLUSTRATIVE 2026 PROJECTION")
print("Extraction index:", round(extraction_prediction, 2))
print("Availability index:", round(availability_prediction, 2))

# Save trained models
joblib.dump(
    {
        "extraction": extraction_model,
        "availability": availability_model
    },
    "models/extraction_trend_models.pkl"
)

print("\nDataset and models saved successfully!")