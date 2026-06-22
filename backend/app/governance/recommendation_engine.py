from typing import List, Dict, Any


class RecommendationEngine:
    """
    Generates policy-style recommendations based on governance evaluation results.
    Rules are triggered by risk levels and finding types.
    """

    BASE_RECOMMENDATIONS = [
        "Maintain comprehensive audit logs for all automated credit decisions.",
        "Retrain the model if data drift is detected (review monthly).",
        "Provide plain-language explanations to applicants for rejected decisions.",
        "Conduct a periodic fairness audit (at minimum quarterly).",
        "Ensure model documentation is kept up to date for regulatory review.",
    ]

    def generate_recommendations(
        self,
        performance_risk: float,
        fairness_results: List[Dict],
        privacy_findings: List[Dict],
        explainability_result: Dict,
        final_risk_score: float,
    ) -> List[str]:
        """Generate ordered list of policy recommendations."""
        recs = []

        # Performance
        if performance_risk > 60:
            recs.append(
                "Prioritize model retraining with better features or hyperparameter tuning "
                "to achieve ROC-AUC ≥ 0.85 before deployment."
            )
        elif performance_risk > 25:
            recs.append(
                "Improve model performance. Aim for ROC-AUC ≥ 0.85. "
                "Consider adding domain-specific financial features."
            )

        # Fairness
        high_bias = [
            r["attribute"] for r in fairness_results if r.get("bias_level") == "High"
        ]
        medium_bias = [
            r["attribute"] for r in fairness_results if r.get("bias_level") == "Medium"
        ]
        if high_bias:
            recs.append(
                f"Immediately address high bias for attribute(s): {', '.join(high_bias)}. "
                "Apply fairness constraints or rebalance training data."
            )
        if medium_bias:
            recs.append(
                f"Monitor fairness for attribute(s): {', '.join(medium_bias)}. "
                "Add human review for decisions affecting these groups."
            )
        if fairness_results:
            recs.append(
                "Avoid using sensitive demographic attributes (gender, age, caste) "
                "as direct model features for automated financial decisions."
            )

        # Privacy
        pii = [f for f in privacy_findings if f.get("severity") == "High"]
        sensitive = [f for f in privacy_findings if f.get("risk_type") == "Sensitive Attribute"]
        if pii:
            cols = ", ".join(f["column_name"] for f in pii)
            recs.append(
                f"Remove or pseudonymize PII columns: {cols}. "
                "These must not be used in model training."
            )
        if sensitive:
            recs.append(
                "Sensitive demographic attributes detected. "
                "Apply data minimization: use only features strictly necessary for prediction."
            )

        # Explainability
        expl_risk = explainability_result.get("explainability_risk", "Low")
        if expl_risk == "High":
            recs.append(
                "Sensitive attributes appear in top model features. "
                "Remove these features and retrain to eliminate potential discrimination."
            )
        elif expl_risk == "Medium":
            recs.append(
                "Proxy attributes are influential in model decisions. "
                "Review for indirect discrimination and monitor with fairness metrics."
            )

        # Human oversight
        recs.append(
            "Implement a human-in-the-loop review mechanism for all borderline decisions "
            "(model confidence < 70%). Automated decisions alone are insufficient for high-stakes credit."
        )

        # High-level risk
        if final_risk_score > 60:
            recs.append(
                "Overall governance risk is HIGH. Do not deploy this model in production "
                "without addressing all High-severity findings listed in this report."
            )

        # Add base recommendations
        recs.extend(self.BASE_RECOMMENDATIONS)

        return recs
