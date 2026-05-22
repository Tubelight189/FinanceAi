from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import numpy as np


# =====================================
# LOAD MODEL
# =====================================

app = FastAPI()

model = joblib.load(
    "expense_prediction_model.pkl"
)


# =====================================
# INPUT SCHEMA
# =====================================

class ExpenseInput(BaseModel):
    MONTHLY_EXPENSE_ON_FOOD: float
    MONTHLY_EXPENSE_ON_HOUSE_RENT: float
    MONTHLY_EXPENSE_ON_EMI_FOR_HOUSE: float
    MONTHLY_EXPENSE_ON_EMI_FOR_VEHICLES: float
    MONTHLY_EXPENSE_ON_HEALTH: float
    MONTHLY_EXPENSE_ON_HEALTH_SUPPLEMENTS: float
    MONTHLY_EXPENSE_ON_EDUCATION: float


# =====================================
# HOME ROUTE
# =====================================

@app.get("/")
def home():
    return {
        "message": "Expense Prediction API Running"
    }


# =====================================
# PREDICTION ROUTE
# =====================================

@app.post("/predict")
def predict(data: ExpenseInput):

    # ratio feature engineering
    total_base = (
        data.MONTHLY_EXPENSE_ON_FOOD
        + data.MONTHLY_EXPENSE_ON_HOUSE_RENT
        + data.MONTHLY_EXPENSE_ON_EDUCATION
        + data.MONTHLY_EXPENSE_ON_HEALTH
        + data.MONTHLY_EXPENSE_ON_HEALTH_SUPPLEMENTS
        + data.MONTHLY_EXPENSE_ON_EMI_FOR_HOUSE
        + data.MONTHLY_EXPENSE_ON_EMI_FOR_VEHICLES
    )

    if total_base == 0:
        total_base = 1

    food_ratio = (
        data.MONTHLY_EXPENSE_ON_FOOD
        / total_base
    )

    rent_ratio = (
        data.MONTHLY_EXPENSE_ON_HOUSE_RENT
        / total_base
    )

    emi_ratio = (
        data.MONTHLY_EXPENSE_ON_EMI_FOR_HOUSE
        + data.MONTHLY_EXPENSE_ON_EMI_FOR_VEHICLES
    ) / total_base

    health_ratio = (
        data.MONTHLY_EXPENSE_ON_HEALTH
        + data.MONTHLY_EXPENSE_ON_HEALTH_SUPPLEMENTS
    ) / total_base

    education_ratio = (
        data.MONTHLY_EXPENSE_ON_EDUCATION
        / total_base
    )

    features = np.array([[
        data.MONTHLY_EXPENSE_ON_FOOD,
        data.MONTHLY_EXPENSE_ON_HOUSE_RENT,
        data.MONTHLY_EXPENSE_ON_EMI_FOR_HOUSE,
        data.MONTHLY_EXPENSE_ON_EMI_FOR_VEHICLES,
        data.MONTHLY_EXPENSE_ON_HEALTH,
        data.MONTHLY_EXPENSE_ON_HEALTH_SUPPLEMENTS,
        data.MONTHLY_EXPENSE_ON_EDUCATION,
        food_ratio,
        rent_ratio,
        emi_ratio,
        health_ratio,
        education_ratio
    ]])
    
    prediction_log = model.predict(features)[0]
    
    prediction_actual = np.expm1(
        prediction_log
    )
    return {
        "predicted_total_expenditure": round(
            float(prediction_actual),
            2
        )
    }