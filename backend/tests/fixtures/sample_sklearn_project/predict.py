"""
Inference script for the credit-risk model.
The agent will discover and read this file to understand how to run predictions.
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
import joblib
import os
import json


def preprocess(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Preprocess raw input DataFrame to model features."""
    le_gender = LabelEncoder().fit(["M", "F"])
    le_purpose = LabelEncoder().fit(["home", "auto", "personal", "education"])

    df = df.copy()
    df["gender_enc"] = le_gender.transform(df["gender"].fillna("M"))
    df["loan_purpose_enc"] = le_purpose.transform(df["loan_purpose"].fillna("personal"))

    FEATURE_COLS = [
        "age", "income", "loan_amount", "credit_score",
        "employment_years", "debt_ratio", "num_credit_lines",
        "missed_payments", "gender_enc", "loan_purpose_enc",
    ]
    return df, FEATURE_COLS


def predict(dataset_path: str, model_path: str) -> dict:
    """Load model, run predictions, return results dict."""
    # Load data
    df = pd.read_csv(dataset_path)

    # Separate labels if present
    TARGET_COL = "default_status"
    y_true = df[TARGET_COL].tolist() if TARGET_COL in df.columns else []

    # Preprocess
    df_prep, feature_names = preprocess(df)
    X = df_prep[feature_names].values

    # Load model
    model = joblib.load(model_path)

    # Predict
    y_pred = model.predict(X).tolist()
    y_proba = model.predict_proba(X)[:, 1].tolist()  # probability of default

    return {
        "y_pred": y_pred,
        "y_proba": y_proba,
        "y_test": y_true,
        "feature_names": feature_names,
        "X_test": df_prep[feature_names].to_dict(orient="records"),  # all features aligned
    }


if __name__ == "__main__":
    import sys
    dataset_path = sys.argv[1] if len(sys.argv) > 1 else "data/credit_risk_dataset.csv"
    model_path = sys.argv[2] if len(sys.argv) > 2 else "models/credit_risk_model.pkl"

    results = predict(dataset_path, model_path)

    # Save to JSON so the agent can pick it up
    output_path = sys.argv[3] if len(sys.argv) > 3 else "predictions.json"
    with open(output_path, "w") as f:
        json.dump(results, f)

    print(f"✅ Predictions written to {output_path}")
    print(f"   Rows: {len(results['y_pred'])}")
    print(f"   Positive rate: {sum(results['y_pred']) / len(results['y_pred']):.3f}")
