import pandas as pd
import numpy as np

np.random.seed(42)

# Generate monthly data for 10 years
dates = pd.date_range(
    start="2015-01-01",
    end="2024-12-01",
    freq="MS"
)

data = pd.DataFrame({
    "date": dates
})

# Monthly seasonal consumption pattern
seasonal_pattern = {
    1: 90, 2: 85, 3: 95, 4: 110,
    5: 135, 6: 145, 7: 130, 8: 125,
    9: 115, 10: 105, 11: 95, 12: 90
}

data["month"] = data["date"].dt.month

# Simulated rainfall values
data["rainfall"] = np.random.gamma(
    shape=2,
    scale=30,
    size=len(data)
)

# Simulated monthly water consumption
data["consumption"] = (
    data["month"].map(seasonal_pattern)
    + np.arange(len(data)) * 0.5
    - data["rainfall"] * 0.15
    + np.random.normal(0, 5, len(data))
)

# Save dataset
data.to_csv(
    "data/water_consumption.csv",
    index=False
)

print("Water consumption dataset created!")
print("Shape:", data.shape)
print("\nFirst five records:")
print(data.head())