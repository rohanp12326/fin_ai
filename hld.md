# HLD: FinAI Guard – Responsible AI Governance Platform for Financial AI Models

## 1. Project Context

**FinAI Guard** is a responsible-AI governance platform for evaluating financial machine-learning models, especially models used in **credit-risk prediction, loan approval, fraud detection, or customer risk scoring**.

This project is highly aligned with the RBI **YP0626FIN01 – Young Professional – Artificial Intelligence** role because the advertisement specifically mentions AI governance, machine-learning concepts, data ethics, emerging technology policy frameworks, regulatory research, data privacy, responsible AI adoption, and policy recommendations as relevant areas for the role. 

---

## 2. Project Objective

The main objective is to build a platform that can answer this question:

> “Is this financial AI model safe, fair, explainable, privacy-aware, and governance-ready?”

The system will evaluate an ML model from four major angles:

1. **Model Performance**
   Checks accuracy, precision, recall, F1-score, ROC-AUC, confusion matrix.

2. **Fairness and Bias**
   Checks whether the model creates unfair outcomes for protected/sensitive groups.

3. **Explainability**
   Explains why the model made a decision using SHAP/LIME.

4. **Governance and Policy Reporting**
   Generates a regulator-style AI governance report with risks, observations, and recommendations.

---

# 3. System Overview

## 3.1 High-Level Summary

The user uploads or selects a financial dataset. The system trains or loads an ML model, evaluates it, runs responsible-AI checks, calculates a governance risk score, and generates a policy-style PDF report.

## 3.2 One-Line Architecture

> Dataset → ML Model → Responsible AI Evaluation Engine → Risk Scoring Engine → Dashboard → Governance Report

---

# 4. Target Users

| User Type          | Role in System                                              |
| ------------------ | ----------------------------------------------------------- |
| AI/ML Developer    | Uploads dataset, trains model, checks model performance     |
| Risk Analyst       | Reviews model fairness, explainability, and risk score      |
| Policy Researcher  | Uses generated report for AI governance recommendations     |
| Regulator/Reviewer | Reviews whether the model follows responsible-AI principles |
| Admin              | Manages datasets, reports, and user access                  |

---

# 5. Scope of the Project

## 5.1 MVP Scope

The MVP should include:

* Credit-risk prediction model
* Dataset upload/selection
* ML model training
* Model performance dashboard
* Fairness/bias metrics
* SHAP-based explainability
* Sensitive-data detection
* Risk scoring engine
* Responsible-AI governance report generation
* Downloadable PDF report

## 5.2 Advanced Scope

Later, you can add:

* RAG-based regulatory document assistant
* Model drift monitoring
* Human-in-the-loop review workflow
* Audit log system
* Role-based access control
* Multiple model comparison
* Integration with RBI/fintech policy documents
* Automated policy brief generation using LLMs

---

# 6. Functional Requirements

## 6.1 Dataset Management

The system should allow users to:

* Upload CSV dataset
* Select sample financial dataset
* View dataset summary
* Detect missing values
* Detect duplicate records
* Detect sensitive columns such as age, gender, marital status, income, location, employment type
* Split data into train/test sets

Example dataset fields:

| Field             | Description                            |
| ----------------- | -------------------------------------- |
| age               | Applicant age                          |
| income            | Monthly/annual income                  |
| employment_status | Salaried/self-employed/unemployed      |
| credit_history    | Past credit behavior                   |
| loan_amount       | Requested loan amount                  |
| loan_duration     | Duration of loan                       |
| default_status    | Target variable: default or no default |

---

## 6.2 Model Training

The system should support basic ML models:

* Logistic Regression
* Decision Tree
* Random Forest
* XGBoost, optional
* LightGBM, optional

The model should predict:

> Whether the applicant is high-risk or low-risk.

The system should show:

* Training status
* Model selected
* Feature list
* Target variable
* Train/test split ratio
* Model version

---

## 6.3 Model Performance Evaluation

The system should calculate:

* Accuracy
* Precision
* Recall
* F1-score
* ROC-AUC
* Confusion matrix
* False positive rate
* False negative rate

For a financial AI system, recall and false negatives are important because wrongly classifying a high-risk borrower as low-risk can create credit risk.

---

## 6.4 Fairness and Bias Evaluation

The system should check whether the model behaves differently across sensitive groups.

Example:

* Male vs Female approval rate
* Young vs Old applicant rejection rate
* Urban vs Rural applicant rejection rate
* Salaried vs Self-employed applicant classification

Fairness metrics:

| Metric                         | Meaning                                                 |
| ------------------------------ | ------------------------------------------------------- |
| Demographic Parity Difference  | Checks whether approval rates differ between groups     |
| Equal Opportunity Difference   | Checks whether qualified applicants are treated equally |
| Disparate Impact Ratio         | Checks whether one group is disproportionately affected |
| Group-wise False Positive Rate | Checks incorrect approvals by group                     |
| Group-wise False Negative Rate | Checks incorrect rejections by group                    |

The fairness engine should mark risk as:

| Bias Level | Condition                          |
| ---------- | ---------------------------------- |
| Low        | Difference between groups is small |
| Medium     | Noticeable difference exists       |
| High       | Strong unfair pattern detected     |

---

## 6.5 Explainability Module

The explainability module should explain:

* Why a model approved a loan
* Why a model rejected a loan
* Which features influenced the decision most
* Whether the model is depending too much on sensitive variables

Use:

* SHAP summary plot
* SHAP force plot
* Feature importance chart
* Local explanation for one applicant
* Global explanation for full dataset

Example output:

> The model rejected this applicant mainly because of low income, poor credit history, high loan amount, and short employment duration.

---

## 6.6 Privacy and Data Ethics Module

This module checks whether the dataset contains risky or sensitive data.

It should detect:

* Personally identifiable information
* Sensitive demographic attributes
* Unnecessary personal fields
* Columns that may create indirect discrimination
* Missing consent-related metadata, if applicable

Risk categories:

| Risk Type             | Example                                    |
| --------------------- | ------------------------------------------ |
| Direct PII            | Name, phone number, email, Aadhaar-like ID |
| Sensitive Attribute   | Gender, caste, religion, health status     |
| Proxy Attribute       | Pin code, location, occupation             |
| Financial Sensitivity | Income, credit history, debt               |

The module should recommend:

* Remove unnecessary PII
* Mask sensitive fields
* Avoid using protected attributes for decision-making
* Use explainability for high-impact decisions
* Require human review for borderline cases

---

## 6.7 Risk Scoring Engine

The risk scoring engine calculates the overall governance risk of the AI model.

### Input Factors

| Factor                 | Weight |
| ---------------------- | ------ |
| Model performance risk | 20%    |
| Fairness/bias risk     | 30%    |
| Explainability risk    | 20%    |
| Privacy risk           | 20%    |
| Human oversight risk   | 10%    |

### Output

The final result should be:

| Score Range | Risk Level  |
| ----------- | ----------- |
| 0–30        | Low Risk    |
| 31–60       | Medium Risk |
| 61–100      | High Risk   |

Example:

```text
Overall AI Governance Risk Score: 68/100
Risk Level: High
Main reasons:
- High approval-rate difference across age groups
- Sensitive attribute used in model training
- Low explainability for rejected applications
- No human-review mechanism for borderline decisions
```

---

## 6.8 Governance Report Generator

This is the most important part of the project.

The system should generate a downloadable PDF report titled:

**AI Governance Assessment Report for Financial ML Model**

Report sections:

1. Executive Summary
2. Model Purpose
3. Dataset Description
4. Model Performance Summary
5. Fairness and Bias Analysis
6. Explainability Analysis
7. Privacy and Data Ethics Review
8. Human Oversight Recommendation
9. Governance Risk Score
10. Key Risks Identified
11. Recommended Mitigation Measures
12. Final Approval Status

Final status can be:

| Status                   | Meaning                                 |
| ------------------------ | --------------------------------------- |
| Approved                 | Low risk, acceptable for controlled use |
| Approved with Conditions | Medium risk, needs safeguards           |
| Not Recommended          | High risk, requires redesign or review  |

---

# 7. Non-Functional Requirements

## 7.1 Security

* Uploaded datasets should not be publicly accessible.
* Sensitive columns should be flagged.
* Reports should be stored securely.
* Admin-only access for deleting datasets/reports.
* No raw data should be sent to external APIs in MVP.

## 7.2 Privacy

* Store minimum required data.
* Mask PII in dashboard.
* Add data-retention rules.
* Avoid storing unnecessary user-uploaded datasets permanently.
* Provide option to delete dataset and generated reports.

## 7.3 Explainability

* Every high-risk prediction should have an explanation.
* Every report should include global and local model explanations.
* Governance report should use simple policy-friendly language.

## 7.4 Reliability

* System should handle invalid CSV files.
* System should detect missing target column.
* System should show proper error messages.
* Evaluation should be reproducible with fixed random seed.

## 7.5 Usability

* Dashboard should be simple enough for non-technical policy reviewers.
* Charts should be clear.
* Risk level should be visible at the top.
* Report should be downloadable in one click.

---

# 8. High-Level Architecture

```mermaid
flowchart TD
    A[User Uploads Dataset] --> B[Data Validation Layer]
    B --> C[Data Preprocessing Engine]
    C --> D[ML Model Training Engine]
    D --> E[Model Evaluation Module]
    D --> F[Explainability Module]
    C --> G[Privacy & Sensitive Data Scanner]
    D --> H[Fairness & Bias Evaluation Engine]
    E --> I[Risk Scoring Engine]
    F --> I
    G --> I
    H --> I
    I --> J[Responsible AI Dashboard]
    I --> K[Governance Report Generator]
    K --> L[Downloadable PDF Report]
```

---

# 9. Component Design

## 9.1 Frontend Dashboard

Recommended stack:

* Streamlit for MVP
  or
* React + FastAPI for stronger portfolio presentation

Main screens:

1. Home Page
2. Dataset Upload Page
3. Model Training Page
4. Performance Dashboard
5. Fairness Dashboard
6. Explainability Dashboard
7. Privacy Risk Page
8. Governance Report Page

For quick development, use **Streamlit**. For a stronger engineering portfolio, use **React + FastAPI**.

---

## 9.2 Backend API

Recommended backend:

* FastAPI
* Python
* scikit-learn
* Pandas
* SHAP
* ReportLab/WeasyPrint for PDF generation

Main backend responsibilities:

* Dataset upload
* Data validation
* Model training
* Model evaluation
* Fairness metrics calculation
* SHAP explanation generation
* Risk score calculation
* PDF report generation

---

## 9.3 ML Engine

Responsibilities:

* Read processed dataset
* Split data into train/test
* Train selected model
* Store trained model temporarily
* Generate predictions
* Send predictions to evaluation modules

Models:

```text
Baseline: Logistic Regression
Main Model: Random Forest
Optional: XGBoost
```

---

## 9.4 Responsible AI Engine

This is the core module.

Submodules:

```text
Responsible AI Engine
│
├── Performance Evaluator
├── Fairness Evaluator
├── Explainability Evaluator
├── Privacy Risk Scanner
├── Human Oversight Recommender
└── Governance Risk Scorer
```

---

## 9.5 Report Generator

The report generator takes structured outputs from all modules and creates a PDF.

Inputs:

* Dataset summary
* Model performance metrics
* Fairness metrics
* SHAP explanations
* Privacy findings
* Risk score
* Recommendations

Output:

* PDF report
* JSON report
* Dashboard summary

---

# 10. Data Flow

## 10.1 Dataset Upload Flow

```text
User uploads CSV
    ↓
System validates file format
    ↓
System checks missing values and column types
    ↓
System detects target column
    ↓
System detects sensitive columns
    ↓
Cleaned dataset is passed to model-training engine
```

---

## 10.2 Model Evaluation Flow

```text
Clean dataset
    ↓
Train/test split
    ↓
Train ML model
    ↓
Generate predictions
    ↓
Calculate performance metrics
    ↓
Send outputs to fairness, explainability, and risk modules
```

---

## 10.3 Governance Report Flow

```text
Performance results
Fairness results
Privacy findings
Explainability results
    ↓
Risk scoring engine
    ↓
Policy recommendation engine
    ↓
PDF report generator
    ↓
Final downloadable governance report
```

---

# 11. Suggested Database Design

For MVP, SQLite is enough. For better project quality, use PostgreSQL.

## 11.1 Tables

### users

| Column     | Type      |
| ---------- | --------- |
| id         | UUID      |
| name       | String    |
| email      | String    |
| role       | String    |
| created_at | Timestamp |

### datasets

| Column            | Type      |
| ----------------- | --------- |
| id                | UUID      |
| user_id           | UUID      |
| filename          | String    |
| row_count         | Integer   |
| column_count      | Integer   |
| sensitive_columns | JSON      |
| uploaded_at       | Timestamp |

### model_runs

| Column        | Type      |
| ------------- | --------- |
| id            | UUID      |
| dataset_id    | UUID      |
| model_type    | String    |
| target_column | String    |
| accuracy      | Float     |
| precision     | Float     |
| recall        | Float     |
| f1_score      | Float     |
| roc_auc       | Float     |
| created_at    | Timestamp |

### fairness_results

| Column                        | Type   |
| ----------------------------- | ------ |
| id                            | UUID   |
| model_run_id                  | UUID   |
| sensitive_attribute           | String |
| demographic_parity_difference | Float  |
| equal_opportunity_difference  | Float  |
| disparate_impact_ratio        | Float  |
| bias_level                    | String |

### privacy_findings

| Column         | Type   |
| -------------- | ------ |
| id             | UUID   |
| dataset_id     | UUID   |
| column_name    | String |
| risk_type      | String |
| severity       | String |
| recommendation | Text   |

### governance_reports

| Column          | Type      |
| --------------- | --------- |
| id              | UUID      |
| model_run_id    | UUID      |
| risk_score      | Integer   |
| risk_level      | String    |
| approval_status | String    |
| report_path     | String    |
| created_at      | Timestamp |

---

# 12. API Design

## 12.1 Upload Dataset

```http
POST /api/datasets/upload
```

Request:

```text
CSV file
```

Response:

```json
{
  "dataset_id": "uuid",
  "filename": "credit_risk.csv",
  "rows": 1000,
  "columns": 18,
  "sensitive_columns": ["age", "gender", "employment_status"]
}
```

---

## 12.2 Train Model

```http
POST /api/models/train
```

Request:

```json
{
  "dataset_id": "uuid",
  "target_column": "default_status",
  "model_type": "random_forest",
  "test_size": 0.2
}
```

Response:

```json
{
  "model_run_id": "uuid",
  "status": "trained",
  "accuracy": 0.84,
  "precision": 0.81,
  "recall": 0.78,
  "f1_score": 0.79,
  "roc_auc": 0.86
}
```

---

## 12.3 Run Fairness Evaluation

```http
POST /api/evaluation/fairness
```

Request:

```json
{
  "model_run_id": "uuid",
  "sensitive_attributes": ["age", "gender"]
}
```

Response:

```json
{
  "bias_level": "Medium",
  "findings": [
    {
      "attribute": "age",
      "demographic_parity_difference": 0.18,
      "disparate_impact_ratio": 0.72,
      "recommendation": "Review age-related decision impact and add human oversight for borderline cases."
    }
  ]
}
```

---

## 12.4 Generate Explainability

```http
GET /api/evaluation/explainability/{model_run_id}
```

Response:

```json
{
  "top_features": [
    "credit_history",
    "income",
    "loan_amount",
    "employment_duration"
  ],
  "explanation_summary": "The model depends heavily on credit history and income."
}
```

---

## 12.5 Generate Governance Report

```http
POST /api/reports/generate
```

Request:

```json
{
  "model_run_id": "uuid"
}
```

Response:

```json
{
  "report_id": "uuid",
  "risk_score": 64,
  "risk_level": "High",
  "approval_status": "Approved with Conditions",
  "download_url": "/reports/report_uuid.pdf"
}
```

---

# 13. Risk Scoring Logic

## 13.1 Sample Formula

```text
Final Risk Score =
Performance Risk × 0.20 +
Fairness Risk × 0.30 +
Explainability Risk × 0.20 +
Privacy Risk × 0.20 +
Human Oversight Risk × 0.10
```

## 13.2 Example Risk Mapping

| Module               | Score |
| -------------------- | ----- |
| Performance Risk     | 25    |
| Fairness Risk        | 70    |
| Explainability Risk  | 45    |
| Privacy Risk         | 60    |
| Human Oversight Risk | 80    |

Final score:

```text
25×0.20 + 70×0.30 + 45×0.20 + 60×0.20 + 80×0.10 = 55
```

Output:

```text
Risk Level: Medium
Approval Status: Approved with Conditions
```

---

# 14. Dashboard Design

## 14.1 Dashboard Header

Show:

```text
Project: FinAI Guard
Model: Random Forest Credit Risk Classifier
Dataset: credit_risk.csv
Overall Governance Risk: Medium
Approval Status: Approved with Conditions
```

---

## 14.2 Main Dashboard Cards

Cards:

1. Model Accuracy
2. Fairness Risk
3. Privacy Risk
4. Explainability Score
5. Final Governance Risk Score
6. Approval Status

---

## 14.3 Charts

Recommended charts:

* Confusion matrix
* ROC curve
* Feature importance chart
* SHAP summary chart
* Group-wise approval/rejection rate
* Bias comparison chart
* Risk score breakdown chart

---

# 15. Governance Report Template

## Title

**AI Governance Assessment Report for Credit-Risk Prediction Model**

## Executive Summary

This section gives a short overview of the model, dataset, main risks, and final recommendation.

## Model Purpose

Explain why the model exists.

Example:

> The model is designed to classify loan applicants into low-risk and high-risk categories based on financial and credit-related features.

## Dataset Summary

Include:

* Number of records
* Number of columns
* Target variable
* Sensitive attributes detected
* Missing values
* Data-quality issues

## Model Performance

Include:

* Accuracy
* Precision
* Recall
* F1-score
* ROC-AUC
* Confusion matrix summary

## Fairness Assessment

Include:

* Sensitive groups analyzed
* Approval rate difference
* Rejection rate difference
* Disparate impact
* Bias level

## Explainability Assessment

Include:

* Top decision features
* SHAP interpretation
* Any suspicious feature dependency
* Whether the model is interpretable enough for financial use

## Privacy and Data Ethics Assessment

Include:

* Sensitive columns found
* PII risk
* Proxy discrimination risk
* Data minimization recommendation

## Human Oversight Recommendation

Example:

> Applications with model confidence below 70% should be routed for manual review.

## Final Governance Score

Example:

```text
Overall Risk Score: 58/100
Risk Level: Medium
Final Status: Approved with Conditions
```

## Policy Recommendations

Example recommendations:

* Avoid using sensitive attributes directly in model training.
* Add human review for borderline cases.
* Monitor model drift monthly.
* Maintain audit logs for automated decisions.
* Provide explainability for rejected applications.
* Review fairness metrics before model deployment.

---

# 16. Technology Stack

## MVP Stack

| Layer             | Technology                  |
| ----------------- | --------------------------- |
| Frontend          | Streamlit                   |
| Backend           | Python                      |
| ML                | scikit-learn                |
| Data Processing   | Pandas, NumPy               |
| Explainability    | SHAP                        |
| Visualization     | Plotly/Matplotlib           |
| Report Generation | ReportLab / WeasyPrint      |
| Storage           | SQLite / local file storage |

## Strong Portfolio Stack

| Layer          | Technology                  |
| -------------- | --------------------------- |
| Frontend       | React / Next.js             |
| Backend        | FastAPI                     |
| ML             | scikit-learn, XGBoost       |
| Database       | PostgreSQL                  |
| Storage        | Local/S3-compatible storage |
| Explainability | SHAP                        |
| Reports        | WeasyPrint                  |
| Deployment     | Docker + Render/Railway/VPS |

For speed, build MVP in **Streamlit** first. Then convert to **FastAPI + React** only if you have time.

---

# 17. Deployment Architecture

## Simple MVP Deployment

```text
User Browser
    ↓
Streamlit App
    ↓
Python ML Engine
    ↓
Local Storage / SQLite
    ↓
PDF Report Output
```

## Stronger Deployment

```text
User Browser
    ↓
React Frontend
    ↓
FastAPI Backend
    ↓
ML Evaluation Services
    ↓
PostgreSQL Database
    ↓
Report Storage
```

---

# 18. Security Design

Security controls:

* Validate uploaded file type.
* Limit file size.
* Store uploaded files in a private directory.
* Mask detected PII.
* Do not expose raw dataset through public URLs.
* Add session-based user access.
* Delete temporary files after report generation.
* Keep generated reports linked to user/session.
* Avoid external API calls for private datasets in MVP.

---

# 19. Error Handling

| Error Case                | System Response                                  |
| ------------------------- | ------------------------------------------------ |
| Invalid CSV               | Show “Invalid file format”                       |
| Missing target column     | Ask user to select target column                 |
| No numeric columns        | Ask user to preprocess dataset                   |
| Sensitive column detected | Warn user and show privacy risk                  |
| Model training fails      | Show readable failure reason                     |
| SHAP fails                | Continue report with feature importance fallback |
| PDF generation fails      | Allow JSON/HTML report download                  |

---

# 20. Testing Strategy

## 20.1 Unit Tests

Test:

* Dataset validation
* Sensitive-column detection
* Model training function
* Performance metrics calculation
* Fairness metric calculation
* Risk score calculation
* Report generation

## 20.2 Integration Tests

Test full flow:

```text
Upload dataset → Train model → Evaluate fairness → Generate report
```

## 20.3 Manual Test Cases

| Test Case                   | Expected Result            |
| --------------------------- | -------------------------- |
| Upload valid credit dataset | Dataset summary appears    |
| Train model                 | Metrics are generated      |
| Select sensitive attribute  | Fairness report appears    |
| Generate SHAP explanation   | Feature importance appears |
| Generate report             | PDF downloads successfully |
| Dataset has PII             | Privacy warning appears    |

---

# 21. Folder Structure

For a clean MVP:

```text
finai-guard/
│
├── app.py
├── requirements.txt
├── README.md
│
├── data/
│   ├── sample_credit_data.csv
│
├── src/
│   ├── data_loader.py
│   ├── preprocessing.py
│   ├── model_trainer.py
│   ├── performance_evaluator.py
│   ├── fairness_evaluator.py
│   ├── privacy_scanner.py
│   ├── explainability.py
│   ├── risk_scorer.py
│   ├── report_generator.py
│
├── reports/
│   ├── generated_reports/
│
├── assets/
│   ├── charts/
│
└── tests/
    ├── test_model_trainer.py
    ├── test_fairness.py
    ├── test_risk_scorer.py
    ├── test_report_generator.py
```

---

# 22. Implementation Milestones

## Phase 1: Core ML Flow

* Upload/select dataset
* Preprocess data
* Train credit-risk model
* Show model metrics

## Phase 2: Responsible AI Checks

* Add fairness metrics
* Add sensitive-column detection
* Add SHAP explainability
* Add risk score calculation

## Phase 3: Governance Dashboard

* Add dashboard cards
* Add visualizations
* Add bias charts
* Add explainability charts

## Phase 4: Report Generation

* Generate PDF governance report
* Add policy recommendations
* Add final approval status

## Phase 5: Polish for Resume/Interview

* Add README
* Add architecture diagram
* Add screenshots
* Add sample report
* Add demo video
* Deploy app

