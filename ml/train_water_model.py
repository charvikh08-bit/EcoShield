import pandas as pd
import numpy as np
import joblib

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# 1. Load dataset
data = pd.read_csv("data/water_consumption.csv")

data["date"] = pd.to_datetime(data["date"])
data = data.sort_values("date")

# 2. Create historical features
data["previous_month_consumption"] = (
    data["consumption"].shift(1)
)

data["previous_3_month_average"] = (
    data["consumption"].shift(1).rolling(3).mean()
)

# Remove rows without historical values
data = data.dropna().copy()

# 3. Select features and target
features = [
    "month",
    "rainfall",
    "previous_month_consumption",
    "previous_3_month_average"
]

X = data[features]
y = data["consumption"]

# 4. Chronological train-test split
train = data[data["date"] < "2023-01-01"]
test = data[data["date"] >= "2023-01-01"]

X_train = train[features]
X_test = test[features]

y_train = train["consumption"]
y_test = test["consumption"]

# 5. Train Random Forest
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42,
    max_depth=5
)

model.fit(X_train, y_train)

# 6. Make predictions
predictions = model.predict(X_test)

# 7. Evaluate model
mae = mean_absolute_error(y_test, predictions)

rmse = np.sqrt(mean_squared_error(y_test, predictions))

r2 = r2_score(y_test, predictions)

print("\nWATER DEMAND FORECASTING MODEL")
print("--------------------------------")

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print("\nMODEL PERFORMANCE")
print("MAE:", round(mae, 2))
print("RMSE:", round(rmse, 2))
print("R2 Score:", round(r2, 4))

# 8. Compare with previous-month baseline
baseline_predictions = test["previous_month_consumption"]

baseline_mae = mean_absolute_error(
    y_test,
    baseline_predictions
)

print("\nBASELINE COMPARISON")
print("Previous-month baseline MAE:", round(baseline_mae, 2))

# 9. Train final model on all available records
final_model = RandomForestRegressor(
    n_estimators=100,
    random_state=42,
    max_depth=5
)

final_model.fit(X, y)

# 10. Save model
joblib.dump(
    final_model,
    "models/water_demand_model.pkl"
)

print("\nFinal water demand model saved successfully!")