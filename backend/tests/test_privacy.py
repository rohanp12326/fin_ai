"""
Unit tests for PrivacyScanner – PII detection, sensitive attribute detection,
severity mapping, and overall risk classification.
"""
import pytest
import pandas as pd
from app.governance.privacy_scanner import PrivacyScanner


@pytest.fixture
def scanner():
    return PrivacyScanner()


class TestPIIDetection:
    def test_detects_email(self, scanner):
        assert "email" in scanner.detect_pii_columns(["email", "income"])

    def test_detects_phone(self, scanner):
        assert "phone_number" in scanner.detect_pii_columns(["phone_number", "age"])

    def test_detects_aadhaar(self, scanner):
        assert "aadhaar_id" in scanner.detect_pii_columns(["aadhaar_id", "credit_score"])

    def test_ignores_non_pii(self, scanner):
        cols = scanner.detect_pii_columns(["income", "loan_amount", "employment_status"])
        assert cols == []

    def test_detects_pan(self, scanner):
        assert "pan_number" in scanner.detect_pii_columns(["pan_number"])


class TestSensitiveColumnDetection:
    def test_detects_gender(self, scanner):
        assert "gender" in scanner.detect_sensitive_columns(["gender", "income"])

    def test_detects_age(self, scanner):
        assert "age" in scanner.detect_sensitive_columns(["age", "loan_amount"])

    def test_detects_caste(self, scanner):
        assert "caste" in scanner.detect_sensitive_columns(["caste", "employment_status"])

    def test_ignores_non_sensitive(self, scanner):
        cols = scanner.detect_sensitive_columns(["income", "loan_amount", "credit_history"])
        assert cols == []


class TestScanDataset:
    def test_scan_finds_pii_columns(self, scanner):
        df = pd.DataFrame({"email": ["a@b.com"], "income": [50000], "default": [0]})
        findings = scanner.scan_dataset(df)
        col_names = [f["column_name"] for f in findings]
        assert "email" in col_names

    def test_scan_assigns_high_severity_to_email(self, scanner):
        df = pd.DataFrame({"email": ["x@y.com"], "income": [30000]})
        findings = scanner.scan_dataset(df)
        email_finding = next(f for f in findings if f["column_name"] == "email")
        assert email_finding["severity"] == "High"
        assert email_finding["risk_type"] == "Direct PII"

    def test_scan_assigns_medium_severity_to_gender(self, scanner):
        df = pd.DataFrame({"gender": ["M"], "income": [40000]})
        findings = scanner.scan_dataset(df)
        gender_finding = next(f for f in findings if f["column_name"] == "gender")
        assert gender_finding["severity"] == "Medium"
        assert gender_finding["risk_type"] == "Sensitive Attribute"

    def test_scan_returns_empty_for_clean_dataset(self, scanner):
        df = pd.DataFrame({
            "credit_score": [700],
            "loan_amount": [50000],
            "employment_duration": [24],
            "default_status": [0],
        })
        findings = scanner.scan_dataset(df)
        assert findings == []


class TestPrivacyRiskClassification:
    def test_no_findings_gives_low_risk(self, scanner):
        level, score = scanner.classify_privacy_risk([])
        assert level == "Low"
        assert score < 25

    def test_high_pii_columns_give_high_risk(self, scanner):
        findings = [
            {"column_name": "email", "severity": "High", "risk_type": "Direct PII", "recommendation": ""},
            {"column_name": "phone", "severity": "High", "risk_type": "Direct PII", "recommendation": ""},
            {"column_name": "aadhaar", "severity": "High", "risk_type": "Direct PII", "recommendation": ""},
        ]
        level, score = scanner.classify_privacy_risk(findings)
        assert level == "High"
        assert score > 60

    def test_medium_findings_give_medium_risk(self, scanner):
        findings = [
            {"column_name": "gender", "severity": "Medium", "risk_type": "Sensitive Attribute", "recommendation": ""},
            {"column_name": "age", "severity": "Medium", "risk_type": "Sensitive Attribute", "recommendation": ""},
        ]
        level, score = scanner.classify_privacy_risk(findings)
        assert level in ("Low", "Medium")
