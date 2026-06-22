"""
Application-wide constants for FinAI Guard.
"""

# ─── Sensitive Column Keywords ───────────────────────────────────────────────
SENSITIVE_KEYWORDS = [
    "age", "gender", "sex", "religion", "caste",
    "marital_status", "marital", "location", "pincode",
    "zip", "zipcode", "employment_status", "race",
    "nationality", "disability", "ethnicity",
]

# ─── PII Column Keywords ─────────────────────────────────────────────────────
PII_KEYWORDS = [
    "name", "email", "phone", "mobile", "aadhaar",
    "pan", "address", "account_number", "ssn", "dob",
    "date_of_birth", "passport", "voter_id", "ip_address",
]

# ─── Proxy Attribute Keywords ─────────────────────────────────────────────────
PROXY_KEYWORDS = [
    "pincode", "zip", "zipcode", "location", "area",
    "district", "occupation", "employer", "industry",
]

# ─── Supported ML Models ──────────────────────────────────────────────────────
SUPPORTED_MODELS = ["logistic_regression", "random_forest", "decision_tree"]
DEFAULT_MODEL = "random_forest"

# ─── Risk Score Weights ──────────────────────────────────────────────────────
RISK_WEIGHTS = {
    "performance": 0.20,
    "fairness": 0.30,
    "explainability": 0.20,
    "privacy": 0.20,
    "human_oversight": 0.10,
}

# ─── Risk Thresholds ─────────────────────────────────────────────────────────
RISK_LOW_MAX = 30
RISK_MEDIUM_MAX = 60

# ─── Performance Risk Thresholds ─────────────────────────────────────────────
PERF_LOW_AUC = 0.85
PERF_MEDIUM_AUC = 0.70

# ─── Fairness Thresholds ─────────────────────────────────────────────────────
FAIRNESS_LOW_DPD = 0.10      # demographic parity difference
FAIRNESS_HIGH_DPD = 0.20
FAIRNESS_LOW_DIR = 0.80      # disparate impact ratio
FAIRNESS_HIGH_DIR = 0.60

# ─── Privacy Severity ─────────────────────────────────────────────────────────
PRIVACY_HIGH_KEYWORDS = [
    "aadhaar", "pan", "phone", "mobile", "email",
    "name", "address", "account_number", "ssn", "passport",
]
PRIVACY_MEDIUM_KEYWORDS = ["age", "gender", "pincode", "location", "marital_status"]
PRIVACY_LOW_KEYWORDS = ["income", "employment_status", "loan_duration"]

# ─── File Limits ─────────────────────────────────────────────────────────────
MIN_ROWS = 100
MIN_FEATURE_COLUMNS = 3
MAX_TARGET_MISSING_PCT = 0.30
