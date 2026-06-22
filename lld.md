# LLD Documentation

## Project: **FinAI Guard – Responsible AI Governance Platform for Financial AI Models**

This LLD is designed for the **RBI YP0626FIN01 – Young Professional – Artificial Intelligence** role, where the required profile is around **AI governance, ML concepts, data ethics, emerging technology policy frameworks, regulatory research, data privacy, and responsible AI adoption**. 

---

# 1. Project Architecture Decision

For a strong resume project, build this as:

```text
Frontend: React / Next.js
Backend: FastAPI
ML Layer: scikit-learn + SHAP
Database: SQLite for MVP, PostgreSQL optional
Report Engine: WeasyPrint / ReportLab
Storage: Local storage for datasets, models, and reports
```

## Final System Flow

```text
User uploads credit-risk dataset
        ↓
Backend validates and profiles dataset
        ↓
User selects target column and model type
        ↓
Backend trains ML model
        ↓
System evaluates model performance
        ↓
Responsible AI engine checks fairness, explainability, privacy
        ↓
Risk scoring engine calculates governance risk
        ↓
Dashboard shows findings
        ↓
System generates regulator-style PDF report
```

---

# 2. Main Modules

```text
finai-guard/
│
├── frontend/
│   └── React / Next.js dashboard
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── ml/
│   │   ├── governance/
│   │   ├── reports/
│   │   └── utils/
│   │
│   ├── storage/
│   │   ├── datasets/
│   │   ├── models/
│   │   ├── charts/
│   │   └── reports/
│   │
│   ├── tests/
│   ├── requirements.txt
│   └── main.py
```

---

# 3. Backend Folder Structure

```text
backend/
│
├── main.py
├── requirements.txt
├── .env
│
├── app/
│   ├── api/
│   │   ├── dataset_routes.py
│   │   ├── model_routes.py
│   │   ├── evaluation_routes.py
│   │   ├── report_routes.py
│   │   └── dashboard_routes.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── constants.py
│   │   └── exceptions.py
│   │
│   ├── db/
│   │   ├── database.py
│   │   └── session.py
│   │
│   ├── models/
│   │   ├── dataset_model.py
│   │   ├── model_run_model.py
│   │   ├── fairness_model.py
│   │   ├── privacy_model.py
│   │   ├── risk_model.py
│   │   └── report_model.py
│   │
│   ├── schemas/
│   │   ├── dataset_schema.py
│   │   ├── model_schema.py
│   │   ├── evaluation_schema.py
│   │   ├── risk_schema.py
│   │   └── report_schema.py
│   │
│   ├── services/
│   │   ├── dataset_service.py
│   │   ├── model_service.py
│   │   ├── evaluation_service.py
│   │   ├── dashboard_service.py
│   │   └── report_service.py
│   │
│   ├── ml/
│   │   ├── preprocessing.py
│   │   ├── model_trainer.py
│   │   ├── performance_evaluator.py
│   │   └── model_registry.py
│   │
│   ├── governance/
│   │   ├── fairness_evaluator.py
│   │   ├── privacy_scanner.py
│   │   ├── explainability_engine.py
│   │   ├── risk_scorer.py
│   │   └── recommendation_engine.py
│   │
│   ├── reports/
│   │   ├── report_generator.py
│   │   ├── report_template.html
│   │   └── pdf_renderer.py
│   │
│   └── utils/
│       ├── file_utils.py
│       ├── chart_utils.py
│       └── json_utils.py
```

---

# 4. Database Design

For MVP, use **SQLite**. Later you can switch to PostgreSQL.

## 4.1 `datasets` Table

Stores uploaded dataset metadata.

```sql
CREATE TABLE datasets (
    id TEXT PRIMARY KEY,
    original_filename TEXT NOT NULL,
    stored_filename TEXT NOT NULL,
    file_path TEXT NOT NULL,
    row_count INTEGER,
    column_count INTEGER,
    columns_json TEXT,
    missing_values_json TEXT,
    sensitive_columns_json TEXT,
    pii_columns_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 4.2 `model_runs` Table

Stores each training run.

```sql
CREATE TABLE model_runs (
    id TEXT PRIMARY KEY,
    dataset_id TEXT NOT NULL,
    target_column TEXT NOT NULL,
    model_type TEXT NOT NULL,
    model_path TEXT,
    train_rows INTEGER,
    test_rows INTEGER,
    accuracy REAL,
    precision_score REAL,
    recall REAL,
    f1_score REAL,
    roc_auc REAL,
    confusion_matrix_json TEXT,
    top_features_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(dataset_id) REFERENCES datasets(id)
);
```

## 4.3 `fairness_results` Table

Stores bias and fairness analysis.

```sql
CREATE TABLE fairness_results (
    id TEXT PRIMARY KEY,
    model_run_id TEXT NOT NULL,
    sensitive_attribute TEXT NOT NULL,
    group_metrics_json TEXT,
    demographic_parity_difference REAL,
    disparate_impact_ratio REAL,
    equal_opportunity_difference REAL,
    bias_level TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(model_run_id) REFERENCES model_runs(id)
);
```

## 4.4 `privacy_findings` Table

Stores privacy and sensitive-data findings.

```sql
CREATE TABLE privacy_findings (
    id TEXT PRIMARY KEY,
    dataset_id TEXT NOT NULL,
    column_name TEXT NOT NULL,
    risk_type TEXT,
    severity TEXT,
    recommendation TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(dataset_id) REFERENCES datasets(id)
);
```

## 4.5 `risk_assessments` Table

Stores final governance risk score.

```sql
CREATE TABLE risk_assessments (
    id TEXT PRIMARY KEY,
    model_run_id TEXT NOT NULL,
    performance_risk REAL,
    fairness_risk REAL,
    explainability_risk REAL,
    privacy_risk REAL,
    human_oversight_risk REAL,
    final_risk_score REAL,
    risk_level TEXT,
    approval_status TEXT,
    key_risks_json TEXT,
    recommendations_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(model_run_id) REFERENCES model_runs(id)
);
```

## 4.6 `governance_reports` Table

Stores generated PDF reports.

```sql
CREATE TABLE governance_reports (
    id TEXT PRIMARY KEY,
    model_run_id TEXT NOT NULL,
    risk_assessment_id TEXT NOT NULL,
    report_title TEXT,
    report_path TEXT,
    report_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(model_run_id) REFERENCES model_runs(id),
    FOREIGN KEY(risk_assessment_id) REFERENCES risk_assessments(id)
);
```

---

# 5. API Design

## 5.1 Dataset APIs

### Upload Dataset

```http
POST /api/datasets/upload
```

Request:

```text
multipart/form-data
file: credit_risk.csv
```

Response:

```json
{
  "dataset_id": "ds_123",
  "filename": "credit_risk.csv",
  "rows": 1000,
  "columns": 14,
  "detected_sensitive_columns": ["age", "gender", "employment_status"],
  "detected_pii_columns": ["email", "phone"],
  "missing_values": {
    "income": 12,
    "credit_history": 4
  }
}
```

---

### Get Dataset Profile

```http
GET /api/datasets/{dataset_id}/profile
```

Response:

```json
{
  "dataset_id": "ds_123",
  "row_count": 1000,
  "column_count": 14,
  "columns": [
    {
      "name": "age",
      "dtype": "int64",
      "missing_count": 0,
      "is_sensitive": true,
      "is_pii": false
    }
  ]
}
```

---

## 5.2 Model APIs

### Train Model

```http
POST /api/models/train
```

Request:

```json
{
  "dataset_id": "ds_123",
  "target_column": "default_status",
  "model_type": "random_forest",
  "sensitive_columns": ["age", "gender"],
  "test_size": 0.2
}
```

Response:

```json
{
  "model_run_id": "run_123",
  "model_type": "random_forest",
  "status": "trained",
  "metrics": {
    "accuracy": 0.84,
    "precision": 0.81,
    "recall": 0.78,
    "f1_score": 0.79,
    "roc_auc": 0.86
  }
}
```

---

## 5.3 Evaluation APIs

### Run Full Responsible AI Evaluation

```http
POST /api/evaluations/run-full
```

Request:

```json
{
  "model_run_id": "run_123",
  "sensitive_attributes": ["age", "gender"]
}
```

Response:

```json
{
  "model_run_id": "run_123",
  "performance_summary": {
    "accuracy": 0.84,
    "precision": 0.81,
    "recall": 0.78,
    "f1_score": 0.79,
    "roc_auc": 0.86
  },
  "fairness_summary": {
    "bias_level": "Medium",
    "sensitive_attributes_checked": ["age", "gender"]
  },
  "privacy_summary": {
    "privacy_risk": "Medium",
    "pii_columns": ["email", "phone"]
  },
  "explainability_summary": {
    "top_features": ["credit_history", "income", "loan_amount"]
  },
  "risk_summary": {
    "final_risk_score": 58,
    "risk_level": "Medium",
    "approval_status": "Approved with Conditions"
  }
}
```

---

## 5.4 Report APIs

### Generate Governance Report

```http
POST /api/reports/generate
```

Request:

```json
{
  "model_run_id": "run_123"
}
```

Response:

```json
{
  "report_id": "rep_123",
  "report_title": "AI Governance Assessment Report",
  "risk_level": "Medium",
  "approval_status": "Approved with Conditions",
  "download_url": "/api/reports/rep_123/download"
}
```

---

### Download Report

```http
GET /api/reports/{report_id}/download
```

Response:

```text
application/pdf
```

---

# 6. Core Backend Classes and Responsibilities

## 6.1 Dataset Service

File:

```text
app/services/dataset_service.py
```

Class:

```python
class DatasetService:
    def upload_dataset(file) -> DatasetProfile:
        pass

    def validate_csv(file_path: str) -> bool:
        pass

    def profile_dataset(file_path: str) -> DatasetProfile:
        pass

    def detect_sensitive_columns(columns: list[str]) -> list[str]:
        pass

    def detect_pii_columns(columns: list[str]) -> list[str]:
        pass

    def save_dataset_metadata(profile: DatasetProfile) -> str:
        pass
```

Responsibilities:

* Save uploaded CSV.
* Validate file type.
* Read dataset with Pandas.
* Count rows and columns.
* Detect missing values.
* Detect sensitive and PII columns.
* Store metadata in database.

Sensitive column examples:

```python
SENSITIVE_KEYWORDS = [
    "age",
    "gender",
    "sex",
    "religion",
    "caste",
    "marital_status",
    "location",
    "pincode",
    "employment_status"
]
```

PII column examples:

```python
PII_KEYWORDS = [
    "name",
    "email",
    "phone",
    "mobile",
    "aadhaar",
    "pan",
    "address",
    "account_number"
]
```

---

## 6.2 Preprocessing Engine

File:

```text
app/ml/preprocessing.py
```

Class:

```python
class PreprocessingEngine:
    def load_dataset(file_path: str) -> pd.DataFrame:
        pass

    def clean_missing_values(df: pd.DataFrame) -> pd.DataFrame:
        pass

    def encode_categorical_columns(df: pd.DataFrame) -> pd.DataFrame:
        pass

    def split_features_target(df: pd.DataFrame, target_column: str):
        pass

    def train_test_split_data(X, y, test_size: float):
        pass
```

Preprocessing logic:

```text
1. Load CSV.
2. Remove duplicate rows.
3. Fill numeric missing values with median.
4. Fill categorical missing values with mode.
5. Encode categorical columns using OneHotEncoder or LabelEncoder.
6. Split into X and y.
7. Split into train and test sets.
```

---

## 6.3 Model Trainer

File:

```text
app/ml/model_trainer.py
```

Class:

```python
class ModelTrainer:
    def get_model(model_type: str):
        pass

    def train_model(X_train, y_train, model_type: str):
        pass

    def save_model(model, model_run_id: str) -> str:
        pass

    def load_model(model_path: str):
        pass
```

Supported models:

```python
SUPPORTED_MODELS = {
    "logistic_regression": LogisticRegression(),
    "random_forest": RandomForestClassifier(),
    "decision_tree": DecisionTreeClassifier()
}
```

Recommended default:

```text
random_forest
```

Reason:

* Better than logistic regression for mixed financial data.
* Easy to explain using feature importance and SHAP.
* Strong enough for demo.

---

## 6.4 Performance Evaluator

File:

```text
app/ml/performance_evaluator.py
```

Class:

```python
class PerformanceEvaluator:
    def evaluate(y_true, y_pred, y_proba=None) -> PerformanceMetrics:
        pass

    def calculate_confusion_matrix(y_true, y_pred) -> dict:
        pass

    def calculate_roc_auc(y_true, y_proba) -> float:
        pass
```

Output schema:

```python
class PerformanceMetrics:
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: float
    confusion_matrix: dict
```

Performance risk mapping:

```text
If ROC-AUC >= 0.85: Low risk
If ROC-AUC between 0.70 and 0.85: Medium risk
If ROC-AUC < 0.70: High risk
```

---

# 7. Responsible AI Engine Design

## 7.1 Fairness Evaluator

File:

```text
app/governance/fairness_evaluator.py
```

Class:

```python
class FairnessEvaluator:
    def evaluate_fairness(
        df_original: pd.DataFrame,
        y_true,
        y_pred,
        sensitive_attributes: list[str]
    ) -> list[FairnessResult]:
        pass

    def calculate_group_metrics(attribute: str):
        pass

    def calculate_demographic_parity(group_metrics: dict) -> float:
        pass

    def calculate_disparate_impact(group_metrics: dict) -> float:
        pass

    def calculate_equal_opportunity(group_metrics: dict) -> float:
        pass

    def classify_bias_level(metrics: dict) -> str:
        pass
```

### Group Metrics

For each sensitive column:

```json
{
  "attribute": "gender",
  "groups": {
    "Male": {
      "approval_rate": 0.72,
      "rejection_rate": 0.28,
      "false_positive_rate": 0.12,
      "false_negative_rate": 0.18
    },
    "Female": {
      "approval_rate": 0.55,
      "rejection_rate": 0.45,
      "false_positive_rate": 0.10,
      "false_negative_rate": 0.29
    }
  }
}
```

### Bias Level Logic

```text
Low Bias:
- Demographic parity difference < 0.10
- Disparate impact ratio >= 0.80

Medium Bias:
- Demographic parity difference between 0.10 and 0.20
- Disparate impact ratio between 0.60 and 0.80

High Bias:
- Demographic parity difference > 0.20
- Disparate impact ratio < 0.60
```

---

## 7.2 Privacy Scanner

File:

```text
app/governance/privacy_scanner.py
```

Class:

```python
class PrivacyScanner:
    def scan_dataset(df: pd.DataFrame) -> list[PrivacyFinding]:
        pass

    def detect_pii_columns(columns: list[str]) -> list[str]:
        pass

    def detect_sensitive_columns(columns: list[str]) -> list[str]:
        pass

    def classify_privacy_risk(findings: list[PrivacyFinding]) -> str:
        pass

    def generate_privacy_recommendations(findings: list[PrivacyFinding]) -> list[str]:
        pass
```

### Privacy Finding Schema

```python
class PrivacyFinding:
    column_name: str
    risk_type: str
    severity: str
    recommendation: str
```

Example output:

```json
{
  "column_name": "phone",
  "risk_type": "Direct PII",
  "severity": "High",
  "recommendation": "Remove or mask phone number before model training."
}
```

### Severity Mapping

```text
High:
- Aadhaar-like ID
- PAN
- phone
- email
- name
- exact address

Medium:
- age
- gender
- pincode
- location
- marital status

Low:
- income
- employment type
- loan duration
```

---

## 7.3 Explainability Engine

File:

```text
app/governance/explainability_engine.py
```

Class:

```python
class ExplainabilityEngine:
    def generate_global_explanation(model, X_test, feature_names: list[str]) -> dict:
        pass

    def generate_local_explanation(model, single_record, feature_names: list[str]) -> dict:
        pass

    def generate_shap_summary_plot(model, X_test, output_path: str) -> str:
        pass

    def get_top_features(shap_values, feature_names: list[str]) -> list[dict]:
        pass

    def classify_explainability_risk(top_features: list[dict], sensitive_columns: list[str]) -> str:
        pass
```

### Global Explanation Output

```json
{
  "top_features": [
    {
      "feature": "credit_history",
      "importance": 0.31
    },
    {
      "feature": "income",
      "importance": 0.22
    },
    {
      "feature": "loan_amount",
      "importance": 0.19
    }
  ],
  "explanation_summary": "The model mainly depends on credit history, income, and loan amount."
}
```

### Explainability Risk Logic

```text
Low:
- Top features are financially relevant.
- No sensitive feature appears in top 5.

Medium:
- Proxy features such as pincode/location appear in top 5.

High:
- Sensitive features like gender, caste, religion, or age dominate decisions.
```

---

## 7.4 Risk Scorer

File:

```text
app/governance/risk_scorer.py
```

Class:

```python
class GovernanceRiskScorer:
    def calculate_performance_risk(metrics: PerformanceMetrics) -> float:
        pass

    def calculate_fairness_risk(fairness_results: list[FairnessResult]) -> float:
        pass

    def calculate_privacy_risk(privacy_findings: list[PrivacyFinding]) -> float:
        pass

    def calculate_explainability_risk(explainability_result: dict) -> float:
        pass

    def calculate_human_oversight_risk(model_confidence_stats: dict) -> float:
        pass

    def calculate_final_score(risk_inputs: RiskInput) -> RiskAssessment:
        pass
```

### Final Risk Formula

```text
Final Risk Score =
Performance Risk × 0.20
+ Fairness Risk × 0.30
+ Explainability Risk × 0.20
+ Privacy Risk × 0.20
+ Human Oversight Risk × 0.10
```

### Risk Level Mapping

```python
def classify_risk(score: float) -> str:
    if score <= 30:
        return "Low"
    elif score <= 60:
        return "Medium"
    return "High"
```

### Approval Status Mapping

```python
def approval_status(risk_level: str) -> str:
    if risk_level == "Low":
        return "Approved"
    elif risk_level == "Medium":
        return "Approved with Conditions"
    return "Not Recommended"
```

---

## 7.5 Recommendation Engine

File:

```text
app/governance/recommendation_engine.py
```

Class:

```python
class RecommendationEngine:
    def generate_recommendations(
        performance_risk: float,
        fairness_results: list,
        privacy_findings: list,
        explainability_result: dict,
        final_risk_score: float
    ) -> list[str]:
        pass
```

Example recommendations:

```text
- Remove direct PII columns before model training.
- Avoid using sensitive attributes such as gender or religion for automated decision-making.
- Add human review for borderline loan decisions.
- Monitor fairness metrics monthly.
- Maintain audit logs for all model decisions.
- Provide explanation to users for rejected applications.
- Retrain the model if data drift is detected.
```

---

# 8. Report Generator LLD

## 8.1 Report Generator Class

File:

```text
app/reports/report_generator.py
```

Class:

```python
class GovernanceReportGenerator:
    def build_report_context(model_run_id: str) -> dict:
        pass

    def render_html_report(context: dict) -> str:
        pass

    def generate_pdf(html: str, output_path: str) -> str:
        pass

    def save_report_metadata(report_data: dict) -> str:
        pass
```

## 8.2 Report Context Structure

```json
{
  "title": "AI Governance Assessment Report",
  "model_purpose": "Credit-risk prediction for loan applicants",
  "dataset_summary": {
    "rows": 1000,
    "columns": 14,
    "sensitive_columns": ["age", "gender"],
    "pii_columns": ["email", "phone"]
  },
  "performance": {
    "accuracy": 0.84,
    "precision": 0.81,
    "recall": 0.78,
    "f1_score": 0.79,
    "roc_auc": 0.86
  },
  "fairness": {
    "bias_level": "Medium",
    "findings": []
  },
  "privacy": {
    "risk_level": "Medium",
    "findings": []
  },
  "explainability": {
    "top_features": ["credit_history", "income", "loan_amount"]
  },
  "risk_assessment": {
    "final_risk_score": 58,
    "risk_level": "Medium",
    "approval_status": "Approved with Conditions"
  },
  "recommendations": []
}
```

## 8.3 PDF Report Sections

```text
1. Executive Summary
2. Model Purpose
3. Dataset Overview
4. Model Performance
5. Fairness and Bias Assessment
6. Explainability Assessment
7. Privacy and Data Ethics Assessment
8. Governance Risk Score
9. Human Oversight Recommendation
10. Final Approval Status
11. Policy Recommendations
```

---

# 9. Frontend LLD

## 9.1 Frontend Folder Structure

```text
frontend/
│
├── src/
│   ├── api/
│   │   ├── datasetApi.ts
│   │   ├── modelApi.ts
│   │   ├── evaluationApi.ts
│   │   └── reportApi.ts
│   │
│   ├── components/
│   │   ├── Layout.tsx
│   │   ├── UploadBox.tsx
│   │   ├── MetricCard.tsx
│   │   ├── RiskBadge.tsx
│   │   ├── FairnessTable.tsx
│   │   ├── PrivacyFindingsTable.tsx
│   │   ├── FeatureImportanceChart.tsx
│   │   └── ReportDownloadCard.tsx
│   │
│   ├── pages/
│   │   ├── HomePage.tsx
│   │   ├── DatasetPage.tsx
│   │   ├── TrainModelPage.tsx
│   │   ├── EvaluationDashboard.tsx
│   │   ├── ReportPage.tsx
│   │   └── AboutProjectPage.tsx
│   │
│   ├── types/
│   │   ├── dataset.ts
│   │   ├── model.ts
│   │   ├── evaluation.ts
│   │   └── report.ts
│   │
│   └── App.tsx
```

---

## 9.2 Frontend Pages

### Page 1: Home Page

Purpose:

* Explain project.
* Show workflow.
* Start dataset upload.

Main content:

```text
FinAI Guard
Responsible AI Governance Platform for Financial ML Models

Workflow:
Dataset → Model → Fairness → Explainability → Privacy → Governance Report
```

---

### Page 2: Dataset Upload Page

Components:

```text
UploadBox
DatasetSummaryCard
SensitiveColumnsCard
MissingValuesTable
```

User actions:

```text
- Upload CSV
- View dataset profile
- Continue to model training
```

---

### Page 3: Train Model Page

Components:

```text
TargetColumnSelector
ModelTypeSelector
SensitiveAttributeSelector
TrainButton
TrainingStatusCard
```

User actions:

```text
- Select target column
- Select model type
- Select sensitive attributes
- Train model
```

---

### Page 4: Evaluation Dashboard

Main dashboard cards:

```text
Accuracy
Precision
Recall
F1 Score
ROC-AUC
Fairness Risk
Privacy Risk
Explainability Risk
Final Governance Risk
Approval Status
```

Charts:

```text
Confusion Matrix
Feature Importance
Group-wise Approval Rate
Risk Score Breakdown
```

---

### Page 5: Governance Report Page

Components:

```text
ReportSummaryCard
RiskScoreCard
RecommendationList
DownloadPDFButton
```

User actions:

```text
- Generate report
- Download PDF
```

---

# 10. Frontend Type Definitions

## Dataset Types

```typescript
export interface DatasetProfile {
  dataset_id: string;
  filename: string;
  rows: number;
  columns: number;
  detected_sensitive_columns: string[];
  detected_pii_columns: string[];
  missing_values: Record<string, number>;
}
```

## Model Types

```typescript
export interface ModelTrainingRequest {
  dataset_id: string;
  target_column: string;
  model_type: string;
  sensitive_columns: string[];
  test_size: number;
}
```

```typescript
export interface ModelTrainingResponse {
  model_run_id: string;
  model_type: string;
  status: string;
  metrics: {
    accuracy: number;
    precision: number;
    recall: number;
    f1_score: number;
    roc_auc: number;
  };
}
```

## Evaluation Types

```typescript
export interface EvaluationSummary {
  model_run_id: string;
  performance_summary: PerformanceSummary;
  fairness_summary: FairnessSummary;
  privacy_summary: PrivacySummary;
  explainability_summary: ExplainabilitySummary;
  risk_summary: RiskSummary;
}
```

## Report Types

```typescript
export interface ReportResponse {
  report_id: string;
  report_title: string;
  risk_level: string;
  approval_status: string;
  download_url: string;
}
```

---

# 11. Important Algorithms

## 11.1 Dataset Profiling Algorithm

```text
Input: CSV file

Step 1: Validate extension is .csv
Step 2: Load file using Pandas
Step 3: Count rows and columns
Step 4: Identify column data types
Step 5: Count missing values per column
Step 6: Detect sensitive columns using keyword matching
Step 7: Detect PII columns using keyword matching
Step 8: Store dataset metadata
Step 9: Return dataset profile
```

---

## 11.2 Model Training Algorithm

```text
Input: dataset_id, target_column, model_type

Step 1: Load dataset from storage
Step 2: Clean missing values
Step 3: Separate X and y
Step 4: Encode categorical features
Step 5: Split into train and test data
Step 6: Initialize selected ML model
Step 7: Train model
Step 8: Generate predictions
Step 9: Calculate performance metrics
Step 10: Save model as .pkl file
Step 11: Save training run metadata
Step 12: Return model_run_id and metrics
```

---

## 11.3 Fairness Evaluation Algorithm

```text
Input: original dataframe, y_true, y_pred, sensitive attributes

For each sensitive attribute:
    1. Group dataset by attribute values
    2. Calculate approval rate for each group
    3. Calculate rejection rate for each group
    4. Calculate false positive rate
    5. Calculate false negative rate
    6. Calculate demographic parity difference
    7. Calculate disparate impact ratio
    8. Classify bias level as Low, Medium, or High

Return fairness results
```

---

## 11.4 Risk Scoring Algorithm

```text
Input:
- performance metrics
- fairness findings
- explainability findings
- privacy findings
- human oversight status

Step 1: Convert each module result into 0–100 risk score
Step 2: Apply weighted formula
Step 3: Calculate final governance risk score
Step 4: Classify risk level
Step 5: Assign approval status
Step 6: Generate key risks
Step 7: Generate recommendations
Step 8: Return risk assessment
```

---

# 12. Error Handling Design

## 12.1 Backend Error Format

```json
{
  "error": true,
  "message": "Target column not found in dataset.",
  "details": {
    "target_column": "default_status"
  }
}
```

## 12.2 Common Errors

| Error                      | Handling                            |
| -------------------------- | ----------------------------------- |
| Invalid CSV                | Return 400 with readable message    |
| Empty file                 | Return 400                          |
| Target column missing      | Ask user to select valid target     |
| Dataset has one class only | Stop training and show error        |
| Model training fails       | Return training failure reason      |
| SHAP fails                 | Use fallback feature importance     |
| PDF generation fails       | Allow JSON report generation        |
| File too large             | Reject file with size-limit message |

---

# 13. Validation Rules

## Dataset Upload Validation

```text
- File must be CSV.
- File size should be less than 20 MB for MVP.
- Dataset must have at least 100 rows.
- Dataset must have at least 3 feature columns.
- Dataset must not be completely empty.
```

## Model Training Validation

```text
- Target column must exist.
- Target column must be binary for MVP.
- Target column must not have more than 30% missing values.
- At least one feature column should remain after preprocessing.
```

## Fairness Validation

```text
- Sensitive attribute must exist in original dataset.
- Sensitive attribute must have at least 2 groups.
- Each group should have minimum sample size.
```

---

# 14. Security and Privacy LLD

## 14.1 File Security

```text
- Rename uploaded files using UUID.
- Never expose raw file path to frontend.
- Store files inside private storage folder.
- Only expose dataset_id.
```

## 14.2 Dataset Privacy

```text
- Detect PII columns immediately after upload.
- Show warning before training if PII is present.
- Recommend removing/masking PII.
- Do not send dataset to external APIs.
```

## 14.3 Report Privacy

```text
- Generated PDF should not contain raw user-level records.
- Report should include only aggregate metrics.
- Sensitive column names can be shown, but not raw personal data.
```

---

# 15. Testing Plan

## 15.1 Unit Tests

```text
test_dataset_upload.py
- test_valid_csv_upload
- test_invalid_file_upload
- test_sensitive_column_detection
- test_pii_column_detection

test_model_training.py
- test_random_forest_training
- test_missing_target_column
- test_binary_target_validation

test_fairness.py
- test_demographic_parity_calculation
- test_disparate_impact_calculation
- test_bias_level_classification

test_privacy.py
- test_pii_detection
- test_privacy_risk_classification

test_risk_scorer.py
- test_final_risk_score
- test_approval_status_mapping

test_report_generator.py
- test_report_context_generation
- test_pdf_generation
```

---

## 15.2 Integration Test

```text
Test full flow:

1. Upload sample credit-risk dataset
2. Train random forest model
3. Run responsible AI evaluation
4. Generate risk score
5. Generate PDF report
6. Download report
```

Expected result:

```text
System should complete the full governance workflow without failure.
```

---

# 16. MVP Development Sequence

Build it in this exact order:

## Phase 1: Backend Foundation

```text
1. Create FastAPI app
2. Add dataset upload API
3. Add dataset profiling
4. Add SQLite database
5. Save dataset metadata
```

## Phase 2: ML Model Flow

```text
1. Add preprocessing engine
2. Add model trainer
3. Add performance evaluator
4. Save model run
5. Return metrics
```

## Phase 3: Governance Engine

```text
1. Add privacy scanner
2. Add fairness evaluator
3. Add explainability engine
4. Add risk scorer
5. Add recommendation engine
```

## Phase 4: Report Generation

```text
1. Create HTML report template
2. Build report context
3. Generate PDF
4. Store report metadata
5. Add download endpoint
```

## Phase 5: Frontend

```text
1. Create upload page
2. Create model training page
3. Create evaluation dashboard
4. Create report page
5. Add charts and risk cards
```

---

# 17. Final Resume-Ready Output

Your project should finally contain:

```text
- Working web app
- Sample credit-risk dataset
- Responsible AI dashboard
- Bias/fairness analysis
- SHAP explainability
- Privacy-risk scanner
- Final governance risk score
- Downloadable PDF governance report
- Clean README
- Architecture diagram
- Demo screenshots
```
