from fastapi import FastAPI
from pydantic import BaseModel

# FastAPI app
app = FastAPI()


# --------------------------------------------------
# Request Schema
# --------------------------------------------------

class FinancialInput(BaseModel):
    monthly_income_usd: float
    monthly_expenses_usd: float
    savings_usd: float
    monthly_emi_usd: float
    credit_score: int
    loan_amount_usd: float
    has_loan: int


# --------------------------------------------------
# Helper Functions
# --------------------------------------------------

def classify_status(score):
    """
    Classify final Financial Health Score
    """

    if score >= 85:
        return "Excellent"

    elif score >= 70:
        return "Good"

    elif score >= 55:
        return "Average"

    elif score >= 40:
        return "Risky"

    else:
        return "Critical"


def generate_recommendation(
    dti,
    savings_ratio,
    credit_score,
    expenses,
    income
):
    """
    Generate recommendation based on financial behavior
    """

    if dti > 0.50:
        return "Reduce EMI burden and avoid additional debt"

    elif savings_ratio < 0.10:
        return "Increase monthly savings and build emergency fund"

    elif credit_score < 650:
        return "Improve repayment discipline to raise credit score"

    elif expenses > income * 0.80:
        return "Control monthly expenses and improve budgeting"

    else:
        return "Financial health is stable, continue disciplined planning"


# --------------------------------------------------
# Score Component Functions
# --------------------------------------------------

def calculate_income_score(income, expenses):
    """
    Max Score = 20
    Based on:
    - monthly income
    - expense control
    """

    score = 0

    # Income contribution
    if income >= 8000:
        score += 10

    elif income >= 5000:
        score += 7

    elif income >= 3000:
        score += 5

    else:
        score += 2

    # Expense ratio contribution
    expense_ratio = expenses / income

    if expense_ratio <= 0.50:
        score += 10

    elif expense_ratio <= 0.70:
        score += 7

    elif expense_ratio <= 0.85:
        score += 4

    else:
        score += 1

    return min(score, 20)


def calculate_savings_score(savings, income):
    """
    Max Score = 25
    Based on:
    - savings to income ratio
    - total savings amount
    """

    score = 0
    savings_ratio = savings / income

    # Savings ratio contribution
    if savings_ratio >= 0.30:
        score += 15

    elif savings_ratio >= 0.20:
        score += 10

    elif savings_ratio >= 0.10:
        score += 6

    else:
        score += 2

    # Savings amount contribution
    if savings >= 20000:
        score += 10

    elif savings >= 10000:
        score += 7

    elif savings >= 5000:
        score += 4

    else:
        score += 1

    return min(score, 25)


def calculate_debt_score(emi, income):
    """
    Max Score = 20
    Based on:
    - debt to income ratio
    """

    dti = emi / income
    if income <= 0:
        return 0
    if dti <= 0.20:
        return 20

    elif dti <= 0.35:
        return 15

    elif dti <= 0.50:
        return 8

    else:
        return 3


def calculate_credit_score(credit_score):
    """
    Max Score = 20
    Based on:
    - credit score
    """

    if credit_score >= 750:
        return 20

    elif credit_score >= 700:
        return 15

    elif credit_score >= 650:
        return 10

    elif credit_score >= 600:
        return 5

    else:
        return 2


def calculate_loan_score(has_loan, loan_amount):
    """
    Max Score = 15
    Based on:
    - active loan
    - loan amount
    """

    score = 15

    if has_loan == 1:
        score -= 5

    if loan_amount >= 50000:
        score -= 5

    elif loan_amount >= 20000:
        score -= 3

    return max(score, 0)


def calculate_fhs(data):
    """
    Final Financial Health Score out of 100
    """

    income_score = calculate_income_score(
        data.monthly_income_usd,
        data.monthly_expenses_usd
    )

    savings_score = calculate_savings_score(
        data.savings_usd,
        data.monthly_income_usd
    )

    debt_score = calculate_debt_score(
        data.monthly_emi_usd,
        data.monthly_income_usd
    )

    credit_score = calculate_credit_score(
        data.credit_score
    )

    loan_score = calculate_loan_score(
        data.has_loan,
        data.loan_amount_usd
    )

    total_score = (
        income_score
        + savings_score
        + debt_score
        + credit_score
        + loan_score
    )

    return round(total_score, 2)


# --------------------------------------------------
# Main API Endpoint
# --------------------------------------------------

@app.post("/financial-health-score")
def financial_health_score(data: FinancialInput):
    """
    Main API endpoint
    Returns:
    - FHS Score
    - Status
    - Recommendation
    """

    # Safety check
    if data.monthly_income_usd <= 0:
        return {
            "error": "Monthly income must be greater than 0"
        }

    # Derived values
    savings_ratio = (
        data.savings_usd / data.monthly_income_usd
    )

    dti = (
        data.monthly_emi_usd / data.monthly_income_usd
    )

    # Final Score
    final_score = calculate_fhs(data)

    # Status
    status = classify_status(final_score)

    # Recommendation
    recommendation = generate_recommendation(
        dti,
        savings_ratio,
        data.credit_score,
        data.monthly_expenses_usd,
        data.monthly_income_usd
    )

    return {
        "fhs_score": final_score,
        "status": status,
        "recommendation": recommendation
    }