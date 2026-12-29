from flask import Flask, jsonify, request, render_template
import pandas as pd
import joblib
import os

app = Flask(__name__)

# Load trained models
transaction_model = joblib.load("models/transaction_model.pkl")
water_model = joblib.load("models/water_demand_model.pkl")

extraction_models = joblib.load(
    "models/extraction_trend_models.pkl"
)


# 1. HOME ROUTE
@app.route("/")
def home():
    return render_template("index.html")


# 2. HEALTH CHECK
@app.route("/api/health")
def health():
    return jsonify({
        "status": "success",
        "message": "EcoShield backend is running"
    })


# 3. RAINFALL DATA
@app.route("/api/rainfall")
def rainfall():
    monthly = pd.read_csv("data/monthly_rainfall_summary.csv")
    anomalies = pd.read_csv("data/rainfall_anomaly_events.csv")

    return jsonify({
        "monthly_summary": monthly.to_dict(orient="records"),
        "anomaly_events": anomalies.head(20).to_dict(orient="records")
    })


# 4. GROUNDWATER DATA
@app.route("/api/groundwater")
def groundwater():
    data = pd.read_csv("data/faridabad_groundwater_annual.csv")

    return jsonify({
        "data": data.to_dict(orient="records"),
        "unit": "metres below ground level",
        "note": "A larger value indicates a deeper water table."
    })


# 5. ENVIRONMENTAL RISK
@app.route("/api/environmental-risk")
def environmental_risk():
    rainfall = pd.read_csv("data/rainfall_anomaly_events.csv")
    groundwater = pd.read_csv("data/faridabad_groundwater_annual.csv")

    rainfall["date"] = pd.to_datetime(rainfall["date"])

    rainfall_period = rainfall[
        rainfall["date"].dt.year.between(2020, 2022)
    ]

    groundwater_period = groundwater[
        groundwater["year"].between(2020, 2022)
    ]

    station_changes = groundwater_period.groupby("Station")[
        "groundwater_level"
    ].agg(["first", "last"])

    station_changes = station_changes[
        station_changes["first"].notna()
        & station_changes["last"].notna()
    ]

    station_changes["change"] = (
        station_changes["last"] - station_changes["first"]
    )

    worsening = int((station_changes["change"] > 0).sum())

    total = len(station_changes)

    percentage = (
        worsening / total * 100 if total > 0 else 0
    )

    rainfall_count = len(rainfall_period)

    if rainfall_count >= 3 and percentage >= 60:
        priority = "High"
    elif rainfall_count >= 3 or percentage >= 60:
        priority = "Moderate"
    else:
        priority = "Lower"

    return jsonify({
        "analysis_period": "2020-2022",
        "unusual_rainfall_events": rainfall_count,
        "stations_analysed": total,
        "stations_with_increasing_groundwater_depth": worsening,
        "groundwater_worsening_percentage": round(percentage, 2),
        "monitoring_priority": priority,
        "note": "Prototype monitoring indicator, not an official environmental warning."
    })


# 6. TRANSACTION ANOMALY PREDICTION
@app.route("/api/transactions/predict", methods=["POST"])
def predict_transaction():
    data = request.get_json(silent=True) or {}

    try:
        amount = float(data["amount"])
        quantity = float(data["resource_quantity"])
        frequency = float(data["frequency"])

        if amount < 0 or quantity <= 0 or frequency < 0:
            raise ValueError()

        price_per_unit = amount / quantity

        features = pd.DataFrame([{
            "amount": amount,
            "resource_quantity": quantity,
            "frequency": frequency,
            "price_per_unit": price_per_unit
        }])

        prediction = transaction_model.predict(features)[0]
        score = transaction_model.decision_function(features)[0]

        return jsonify({
            "prediction": (
                "Suspicious" if prediction == -1 else "Normal"
            ),
            "anomaly_score": round(float(score), 4),
            "note": "An anomaly flag is not proof of fraud."
        })

    except (KeyError, TypeError, ValueError):
        return jsonify({
            "error": "Provide valid amount, resource_quantity and frequency."
        }), 400


# 7. WATER DEMAND FORECAST
@app.route("/api/water/forecast", methods=["POST"])
def water_forecast():
    data = request.get_json(silent=True) or {}

    try:
        month = int(data["month"])
        rainfall = float(data["rainfall"])
        previous = float(data["previous_month_consumption"])
        average = float(data["previous_3_month_average"])

        if not 1 <= month <= 12 or min(
            rainfall, previous, average
        ) < 0:
            raise ValueError()

        features = pd.DataFrame([{
            "month": month,
            "rainfall": rainfall,
            "previous_month_consumption": previous,
            "previous_3_month_average": average
        }])

        prediction = water_model.predict(features)[0]

        return jsonify({
            "predicted_consumption": round(float(prediction), 2),
            "unit": "synthetic dataset units",
            "note": "Illustrative model trained on synthetic data."
        })

    except (KeyError, TypeError, ValueError):
        return jsonify({
            "error": "Provide valid month, rainfall, previous_month_consumption and previous_3_month_average."
        }), 400


# 8. RESOURCE EXTRACTION TRENDS
@app.route("/api/extraction")
def extraction():
    data = pd.read_csv("data/extraction.csv")

    future = pd.DataFrame({"year": [2026]})

    extraction_prediction = extraction_models[
        "extraction"
    ].predict(future)[0]

    availability_prediction = extraction_models[
        "availability"
    ].predict(future)[0]

    return jsonify({
        "historical_data": data.to_dict(orient="records"),
        "projection_2026": {
            "extraction_index": round(float(extraction_prediction), 2),
            "availability_index": round(float(availability_prediction), 2)
        },
        "note": "Illustrative projections based on synthetic indices."
    })


if __name__ == "__main__":
    app.run(debug=True)
