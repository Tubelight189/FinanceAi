from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import numpy as np

# Create FastAPI app
app = FastAPI()

# Load trained model
model = joblib.load("overspending_model.pkl")
scaler = joblib.load("scaler.pkl")

# Input schema
class TransactionInput(BaseModel):
    amount: float
    avg_user_spending: float
    monthly_spending: float
    category_avg_spending: float
    z_score: float
    is_weekend: int

# Home route
@app.get("/")
def home():
    return {"message": "Financial Intelligence API Running"}


# Prediction route
@app.post("/detect-anomaly")
def detect_anomaly(data: TransactionInput):
    features = np.array([[
        data.amount,
        data.avg_user_spending,
        data.monthly_spending,
        data.category_avg_spending,
        data.z_score,
        data.is_weekend
    ]])

    features_scaled = scaler.transform(features)

    prediction = model.predict(features_scaled)[0]

    if prediction == -1:
        result = "Overspending Alert"
    else:
        result = "Normal Spending"

    return {
        "prediction": result
    }