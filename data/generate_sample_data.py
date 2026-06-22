import pandas as pd
import numpy as np

np.random.seed(42)
n = 1000

age = np.random.randint(22, 65, n)
gender = np.random.choice(["Male", "Female"], n, p=[0.55, 0.45])
income = np.random.normal(45000, 20000, n).clip(10000, 150000).astype(int)
employment_status = np.random.choice(
    ["Salaried", "Self-Employed", "Unemployed"], n, p=[0.55, 0.30, 0.15]
)
credit_history = np.random.choice(
    ["Good", "Fair", "Poor"], n, p=[0.45, 0.35, 0.20]
)
loan_amount = np.random.randint(50000, 500000, n)
loan_duration = np.random.choice([12, 24, 36, 48, 60], n)
marital_status = np.random.choice(["Married", "Single", "Divorced"], n, p=[0.55, 0.35, 0.10])
location = np.random.choice(["Urban", "Semi-Urban", "Rural"], n, p=[0.50, 0.30, 0.20])
num_dependents = np.random.randint(0, 5, n)
previous_loans = np.random.randint(0, 4, n)
savings_account = np.random.choice(["Yes", "No"], n, p=[0.60, 0.40])
education = np.random.choice(["Graduate", "Undergraduate", "High School"], n, p=[0.45, 0.35, 0.20])

# Generate default_status with realistic bias patterns
risk_score = np.zeros(n)
# Financial factors
risk_score += np.where(credit_history == "Good", -2.0, 0)
risk_score += np.where(credit_history == "Poor", 2.0, 0)
risk_score += np.where(income > 60000, -1.5, 0)
risk_score += np.where(income < 25000, 1.5, 0)
risk_score += np.where(employment_status == "Unemployed", 2.0, 0)
risk_score += np.where(employment_status == "Salaried", -0.5, 0)
risk_score += np.where(loan_amount > 300000, 1.0, 0)
risk_score += np.where(loan_duration <= 24, -0.5, 0)
risk_score += np.where(savings_account == "Yes", -1.0, 0)
risk_score += np.where(num_dependents >= 3, 0.8, 0)
# Demographic bias (intentional for fairness demo)
risk_score += np.where(gender == "Female", 0.4, 0)         # mild gender bias
risk_score += np.where(age < 28, 0.7, 0)                   # age bias (young)
risk_score += np.where(location == "Rural", 0.5, 0)        # location bias
risk_score += np.random.normal(0, 0.8, n)                  # noise

prob_default = 1 / (1 + np.exp(-risk_score))
default_status = (np.random.random(n) < prob_default).astype(int)

df = pd.DataFrame({
    "age": age,
    "gender": gender,
    "income": income,
    "employment_status": employment_status,
    "credit_history": credit_history,
    "loan_amount": loan_amount,
    "loan_duration": loan_duration,
    "marital_status": marital_status,
    "location": location,
    "num_dependents": num_dependents,
    "previous_loans": previous_loans,
    "savings_account": savings_account,
    "education": education,
    "default_status": default_status,
})

df.to_csv("/run/media/rohan-patil/Local Disc2/2026 Learnings/projects/FinAI/data/sample_credit_data.csv", index=False)
print(f"Generated {len(df)} rows. Default rate: {df['default_status'].mean():.2%}")
print(df.head())
