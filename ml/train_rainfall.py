
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import numpy as np

# Load prepared dataset
df = pd.read_csv("data/rainfall_model_data.csv")

df["date"] = pd.to_datetime(df["date"])

# Sort chronologically
df = df.sort_values("date")

# Split into training and testing data
split_date = "2022-01-01"

train_data = df[df["date"] < split_date]
test_data = df[df["date"] >= split_date]

# Select input features
features = [
    "month",
    "previous_day_rainfall",
    "previous_3_days_rainfall"
]

X_train = train_data[features]
y_train = train_data["actual"]

X_test = test_data[features]
y_test = test_data["actual"]

# Create Random Forest model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

# Train model
model.fit(X_train, y_train)

# Make predictions
predictions = model.predict(X_test)

# Evaluate model
mae = mean_absolute_error(y_test, predictions)
rmse = np.sqrt(mean_squared_error(y_test, predictions))
r2 = r2_score(y_test, predictions)

print("\n--- Random Forest Model Results ---")

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print("MAE:", mae)
print("RMSE:", rmse)
print("R2 Score:", r2)

# Baseline evaluation

# Method 1: Predict training-set average rainfall
mean_prediction = np.full(
    len(y_test),
    y_train.mean()
)

# Method 2: Predict using previous day's rainfall
persistence_prediction = test_data["previous_day_rainfall"]

print("\n--- Model Comparison ---")

models = {
    "Mean Baseline": mean_prediction,
    "Persistence Baseline": persistence_prediction,
    "Random Forest": predictions
}

for name, pred in models.items():

    print(f"\n{name}")

    print(
        "MAE:",
        mean_absolute_error(y_test, pred)
    )

    print(
        "RMSE:",
        np.sqrt(mean_squared_error(y_test, pred))
    )

    print(
        "R2 Score:",
        r2_score(y_test, pred)
    )
