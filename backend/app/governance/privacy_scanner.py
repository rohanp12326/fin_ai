import pandas as pd
from typing import List, Dict, Any
from app.core.constants import (
    PII_KEYWORDS, SENSITIVE_KEYWORDS, PROXY_KEYWORDS,
    PRIVACY_HIGH_KEYWORDS, PRIVACY_MEDIUM_KEYWORDS, PRIVACY_LOW_KEYWORDS,
)


class PrivacyScanner:
    """
    Scans dataset columns for PII, sensitive attributes, and proxy attributes.
    Generates per-column privacy findings with severity and recommendations.
    """

    def scan_dataset(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Run full privacy scan on all dataset columns."""
        findings = []
        columns_lower = {col: col.lower() for col in df.columns}

        for col in df.columns:
            col_lower = columns_lower[col]
            finding = self._classify_column(col, col_lower)
            if finding:
                findings.append(finding)
        return findings

    def detect_pii_columns(self, columns: List[str]) -> List[str]:
        """Return columns that match PII keywords."""
        return [c for c in columns if any(k in c.lower() for k in PII_KEYWORDS)]

    def detect_sensitive_columns(self, columns: List[str]) -> List[str]:
        """Return columns that match sensitive attribute keywords."""
        return [c for c in columns if any(k in c.lower() for k in SENSITIVE_KEYWORDS)]

    def _classify_column(self, col: str, col_lower: str) -> Dict[str, Any] | None:
        """Classify a column and return a finding dict or None."""
        # Direct PII — highest risk
        if any(k in col_lower for k in PII_KEYWORDS):
            severity = self._pii_severity(col_lower)
            return {
                "column_name": col,
                "risk_type": "Direct PII",
                "severity": severity,
                "recommendation": (
                    f"Remove or pseudonymize '{col}' before model training. "
                    "PII should not be used as a model feature."
                ),
            }
        # Sensitive demographic attribute
        if any(k in col_lower for k in SENSITIVE_KEYWORDS):
            return {
                "column_name": col,
                "risk_type": "Sensitive Attribute",
                "severity": "Medium",
                "recommendation": (
                    f"Avoid using '{col}' as a direct model feature. "
                    "If required, monitor fairness metrics carefully."
                ),
            }
        # Proxy attribute
        if any(k in col_lower for k in PROXY_KEYWORDS):
            return {
                "column_name": col,
                "risk_type": "Proxy Attribute",
                "severity": "Low",
                "recommendation": (
                    f"'{col}' may act as a proxy for sensitive attributes. "
                    "Review SHAP feature importance for potential indirect discrimination."
                ),
            }
        return None

    def _pii_severity(self, col_lower: str) -> str:
        """Return PII severity level."""
        if any(k in col_lower for k in PRIVACY_HIGH_KEYWORDS):
            return "High"
        elif any(k in col_lower for k in PRIVACY_MEDIUM_KEYWORDS):
            return "Medium"
        return "Low"

    def classify_privacy_risk(self, findings: List[Dict[str, Any]]) -> tuple[str, float]:
        """
        Classify overall privacy risk level and score (0–100).
        """
        if not findings:
            return "Low", 10.0

        high_count = sum(1 for f in findings if f["severity"] == "High")
        med_count = sum(1 for f in findings if f["severity"] == "Medium")

        score = min(100.0, high_count * 30 + med_count * 15 + len(findings) * 5)
        if score > 60:
            level = "High"
        elif score > 25:
            level = "Medium"
        else:
            level = "Low"
        return level, round(score, 1)

    def generate_privacy_recommendations(
        self, findings: List[Dict[str, Any]]
    ) -> List[str]:
        """Return a deduplicated list of privacy recommendations."""
        seen = set()
        recs = []
        for f in findings:
            r = f["recommendation"]
            if r not in seen:
                seen.add(r)
                recs.append(r)
        return recs
