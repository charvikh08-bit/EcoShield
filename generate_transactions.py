
import pandas as pd
import numpy as np

np.random.seed(42)

# Generate normal transactions
normal = pd.DataFrame({
    "transaction_id": range(1, 181),
    "amount": np.random.normal(50000, 12000, 180).clip(5000),
    "resource_quantity": np.random.normal(100, 20, 180).clip(10),
    "frequency": np.random.randint(1, 6, 180)
})

# Generate unusual transactions
suspicious = pd.DataFrame({
    "transaction_id": range(181, 201),
    "amount": np.random.uniform(200000, 500000, 20),
    "resource_quantity": np.random.uniform(10, 30, 20),
    "frequency": np.random.randint(10, 20, 20)
})

# Combine both groups
transactions = pd.concat(
    [normal, suspicious],
    ignore_index=True
)

# Calculate price per unit of resource
transactions["price_per_unit"] = (
    transactions["amount"] /
    transactions["resource_quantity"]
)

# Add a label for checking our simulated data
transactions["is_injected_anomaly"] = [
    0
] * 180 + [
    1
] * 20

# Save dataset
transactions.to_csv(
    "data/transactions.csv",
    index=False
)

print("Transaction dataset created!")

print("\nDataset shape:")
print(transactions.shape)

print("\nFirst five rows:")
print(transactions.head())

print("\nTransaction counts:")
print(transactions["is_injected_anomaly"].value_counts())

print("\nDataset summary:")
print(transactions.describe())
