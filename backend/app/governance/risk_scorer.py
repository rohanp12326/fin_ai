from typing import List, Dict, Any
from app.core.constants import RISK_WEIGHTS, RISK_LOW_MAX, RISK_MEDIUM_MAX


class GovernanceRiskScorer:
    """
    Calculates the final governance risk score using a weighted formula:
    Score = Perf×0.20 + Fair×0.30 + Expl×0.20 + Priv×0.20 + Oversight×0.10
    """

    def calculate_performance_risk(self, metrics: Dict[str, Any]) -> float:
        """Extract precomputed performance risk from metrics dict."""
        return float(metrics.get("performance_risk", 50.0))

    def calculate_fairness_risk(self, fairness_results: List[Dict]) -> float:
        """Average fairness risk score across all attributes."""
        if not fairness_results:
            return 50.0
        scores = [r.get("fairness_risk_score", 50.0) for r in fairness_results]
        return round(sum(scores) / len(scores), 1)

    def calculate_privacy_risk(self, privacy_findings: List[Dict]) -> float:
        """Compute privacy risk score from findings severity counts."""
        if not privacy_findings:
            return 5.0
        high = sum(1 for f in privacy_findings if f.get("severity") == "High")
        med = sum(1 for f in privacy_findings if f.get("severity") == "Medium")
        score = min(100.0, high * 30 + med * 15 + len(privacy_findings) * 3)
        return round(score, 1)

    def calculate_explainability_risk(self, explainability_result: Dict) -> float:
        """Map explainability risk level to numeric score."""
        risk_level = explainability_result.get("explainability_risk", "Medium")
        return {"Low": 20.0, "Medium": 50.0, "High": 80.0}.get(risk_level, 50.0)

    def calculate_human_oversight_risk(self) -> float:
        """
        In MVP: no human review mechanism → fixed risk of 70.
        Can be lowered when oversight features are added.
        """
        return 70.0

    def calculate_final_score(
        self,
        performance_risk: float,
        fairness_risk: float,
        explainability_risk: float,
        privacy_risk: float,
        human_oversight_risk: float,
    ) -> Dict[str, Any]:
        """Apply weighted formula and return full risk assessment dict."""
        w = RISK_WEIGHTS
        final_score = (
            performance_risk * w["performance"]
            + fairness_risk * w["fairness"]
            + explainability_risk * w["explainability"]
            + privacy_risk * w["privacy"]
            + human_oversight_risk * w["human_oversight"]
        )
        final_score = round(min(100.0, max(0.0, final_score)), 1)
        risk_level = self._classify_risk(final_score)
        approval_status = self._approval_status(risk_level)

        return {
            "performance_risk": performance_risk,
            "fairness_risk": fairness_risk,
            "explainability_risk": explainability_risk,
            "privacy_risk": privacy_risk,
            "human_oversight_risk": human_oversight_risk,
            "final_risk_score": final_score,
            "risk_level": risk_level,
            "approval_status": approval_status,
        }

    def _classify_risk(self, score: float) -> str:
        """0–30 = Low, 31–60 = Medium, 61–100 = High."""
        if score <= RISK_LOW_MAX:
            return "Low"
        elif score <= RISK_MEDIUM_MAX:
            return "Medium"
        return "High"

    def _approval_status(self, risk_level: str) -> str:
        """Map risk level to governance approval status."""
        return {
            "Low": "Approved",
            "Medium": "Approved with Conditions",
            "High": "Not Recommended",
        }.get(risk_level, "Not Recommended")

    def generate_key_risks(
        self,
        performance_risk: float,
        fairness_results: List[Dict],
        privacy_findings: List[Dict],
        explainability_result: Dict,
    ) -> List[str]:
        """Identify key risk statements to include in governance report."""
        risks = []

        if performance_risk > 60:
            risks.append("Model has low predictive accuracy (ROC-AUC < 0.70), indicating unreliable decisions.")
        elif performance_risk > 25:
            risks.append("Model has moderate predictive performance; accuracy improvements recommended.")

        for fr in fairness_results:
            if fr.get("bias_level") == "High":
                risks.append(
                    f"High bias detected for '{fr['attribute']}': "
                    f"Demographic parity difference = {fr['demographic_parity_difference']:.2f}, "
                    f"Disparate impact ratio = {fr['disparate_impact_ratio']:.2f}."
                )
            elif fr.get("bias_level") == "Medium":
                risks.append(
                    f"Medium bias detected for '{fr['attribute']}'. "
                    "Approval rates differ significantly across groups."
                )

        pii_cols = [f["column_name"] for f in privacy_findings if f.get("severity") == "High"]
        if pii_cols:
            risks.append(f"Direct PII detected in training dataset: {', '.join(pii_cols)}.")

        expl_risk = explainability_result.get("explainability_risk", "Low")
        if expl_risk == "High":
            risks.append("Sensitive attributes appear in top influential features, raising discrimination risk.")
        elif expl_risk == "Medium":
            risks.append("Proxy attributes found in top features; indirect discrimination possible.")

        risks.append("No automated human-review mechanism present for borderline decisions.")

        return risks
