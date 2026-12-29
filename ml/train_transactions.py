
import pandas as pd
import joblib

from sklearn.ensemble import IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    confusion_matrix
)

# Load transaction data
df = pd.read_csv("data/transactions.csv")

# Select features for the model
features = [
    "amount",
    "resource_quantity",
    "frequency",
    "price_per_unit"
]

X = df[features]

# Keep labels separately for evaluation only
y = df["is_injected_anomaly"]

# Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Create Isolation Forest model
model = IsolationForest(
    n_estimators=100,
    contamination=0.10,
    random_state=42
)

# Train the model WITHOUT the labels
model.fit(X_train)

# Predict anomalies
predictions = model.predict(X_test)

# Isolation Forest returns:
# -1 = anomaly
#  1 = normal

# Convert predictions into 0 and 1
predictions = [
    1 if value == -1 else 0
    for value in predictions
]

# Evaluate model
print("CONFUSION MATRIX")
print(confusion_matrix(y_test, predictions))

print("\nCLASSIFICATION REPORT")
print(
    classification_report(
        y_test,
        predictions,
        target_names=["Normal", "Anomaly"],
        zero_division=0
    )
)

# Train final model on the complete dataset
final_model = IsolationForest(
    n_estimators=100,
    contamination=0.10,
    random_state=42
)

final_model.fit(X)

# Save trained model
joblib.dump(
    final_model,
    "models/transaction_model.pkl"
)

print("\nFinal model saved successfully!")
