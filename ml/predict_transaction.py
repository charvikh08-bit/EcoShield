
import joblib
import pandas as pd

# Load trained model
model = joblib.load("models/transaction_model.pkl")


def predict_transaction(amount, resource_quantity, frequency):

    # Calculate price per unit
    price_per_unit = amount / resource_quantity

    # Prepare input data
    transaction = pd.DataFrame([{
        "amount": amount,
        "resource_quantity": resource_quantity,
        "frequency": frequency,
        "price_per_unit": price_per_unit
    }])

    # Predict
    prediction = model.predict(transaction)[0]

    # Get anomaly score
    score = model.decision_function(transaction)[0]

    # Interpret result
    if prediction == -1:
        result = "Suspicious"
    else:
        result = "Normal"

    return {
        "prediction": result,
        "anomaly_score": round(float(score), 4)
    }


# Test the function
if __name__ == "__main__":

    result = predict_transaction(
        amount=350000,
        resource_quantity=15,
        frequency=15
    )

    print("Transaction Analysis:")
    print(result)
