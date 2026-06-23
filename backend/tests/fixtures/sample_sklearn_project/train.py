"""
Sample ML Project Fixture — for testing the Agent Audit pipeline.
A simple credit-risk classifier using scikit-learn.
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib
import os

# ── Synthetic Dataset ─────────────────────────────────────────────────────────
np.random.seed(42)
N = 500

df = pd.DataFrame({
    "age":              np.random.randint(18, 70, N),
    "gender":           np.random.choice(["M", "F"], N),
    "income":           np.random.randint(20000, 120000, N),
    "loan_amount":      np.random.randint(5000, 80000, N),
    "credit_score":     np.random.randint(300, 850, N),
    "employment_years": np.random.randint(0, 30, N),
    "debt_ratio":       np.random.uniform(0.1, 0.9, N).round(2),
    "num_credit_lines": np.random.randint(1, 10, N),
    "missed_payments":  np.random.randint(0, 5, N),
    "loan_purpose":     np.random.choice(["home", "auto", "personal", "education"], N),
})

# Target: default (1 = default, 0 = no default)
df["default_status"] = (
    (df["credit_score"] < 550).astype(int)
    + (df["debt_ratio"] > 0.6).astype(int)
    + (df["missed_payments"] > 2).astype(int)
).clip(0, 1)

# Encode categoricals
le_gender = LabelEncoder()
le_purpose = LabelEncoder()
df["gender_enc"] = le_gender.fit_transform(df["gender"])
df["loan_purpose_enc"] = le_purpose.fit_transform(df["loan_purpose"])

FEATURE_COLS = [
    "age", "income", "loan_amount", "credit_score",
    "employment_years", "debt_ratio", "num_credit_lines",
    "missed_payments", "gender_enc", "loan_purpose_enc",
]
TARGET_COL = "default_status"

X = df[FEATURE_COLS].values
y = df[TARGET_COL].values

# ── Train ─────────────────────────────────────────────────────────────────────
model = RandomForestClassifier(n_estimators=100, max_depth=6, random_state=42)
model.fit(X, y)

# Attach feature names so the agent can inspect them
model.feature_names_in_ = np.array(FEATURE_COLS)

# ── Save ──────────────────────────────────────────────────────────────────────
os.makedirs("models", exist_ok=True)
joblib.dump(model, "models/credit_risk_model.pkl")
df.to_csv("data/credit_risk_dataset.csv", index=False)

# ── Quick inference check ─────────────────────────────────────────────────────
y_pred = model.predict(X)
accuracy = (y_pred == y).mean()
print(f"✅ Model trained: {type(model).__name__}")
print(f"   Features: {FEATURE_COLS}")
print(f"   Train accuracy: {accuracy:.3f}")
print(f"   Saved to: models/credit_risk_model.pkl")
print(f"   Dataset saved to: data/credit_risk_dataset.csv")
