"""
Unit tests for GovernanceRiskScorer – weighted formula, risk level
classification, approval status mapping, and key risk generation.
"""
import pytest
from app.governance.risk_scorer import GovernanceRiskScorer


@pytest.fixture
def scorer():
    return GovernanceRiskScorer()


class TestFinalRiskScore:
    def test_formula_is_correct(self, scorer):
        """Score = Perf×0.20 + Fair×0.30 + Expl×0.20 + Priv×0.20 + Oversight×0.10"""
        result = scorer.calculate_final_score(
            performance_risk=25.0,
            fairness_risk=70.0,
            explainability_risk=45.0,
            privacy_risk=60.0,
            human_oversight_risk=80.0,
        )
        expected = 25*0.20 + 70*0.30 + 45*0.20 + 60*0.20 + 80*0.10
        assert result["final_risk_score"] == pytest.approx(expected, abs=0.1)

    def test_score_clamped_between_0_and_100(self, scorer):
        result = scorer.calculate_final_score(0.0, 0.0, 0.0, 0.0, 0.0)
        assert result["final_risk_score"] == 0.0

        result = scorer.calculate_final_score(100.0, 100.0, 100.0, 100.0, 100.0)
        assert result["final_risk_score"] == 100.0

    def test_result_contains_all_required_keys(self, scorer):
        result = scorer.calculate_final_score(30, 40, 50, 60, 70)
        for key in ("performance_risk", "fairness_risk", "explainability_risk",
                    "privacy_risk", "human_oversight_risk",
                    "final_risk_score", "risk_level", "approval_status"):
            assert key in result


class TestRiskClassification:
    def test_low_risk_threshold(self, scorer):
        assert scorer._classify_risk(0) == "Low"
        assert scorer._classify_risk(30) == "Low"

    def test_medium_risk_threshold(self, scorer):
        assert scorer._classify_risk(31) == "Medium"
        assert scorer._classify_risk(60) == "Medium"

    def test_high_risk_threshold(self, scorer):
        assert scorer._classify_risk(61) == "High"
        assert scorer._classify_risk(100) == "High"


class TestApprovalStatus:
    def test_low_is_approved(self, scorer):
        assert scorer._approval_status("Low") == "Approved"

    def test_medium_is_approved_with_conditions(self, scorer):
        assert scorer._approval_status("Medium") == "Approved with Conditions"

    def test_high_is_not_recommended(self, scorer):
        assert scorer._approval_status("High") == "Not Recommended"


class TestFairnessRisk:
    def test_empty_fairness_results_returns_default(self, scorer):
        assert scorer.calculate_fairness_risk([]) == 50.0

    def test_averages_risk_scores(self, scorer):
        results = [
            {"fairness_risk_score": 20.0},
            {"fairness_risk_score": 80.0},
        ]
        assert scorer.calculate_fairness_risk(results) == pytest.approx(50.0, abs=0.1)


class TestKeyRisks:
    def test_high_performance_risk_adds_risk_statement(self, scorer):
        risks = scorer.generate_key_risks(
            performance_risk=70.0,
            fairness_results=[],
            privacy_findings=[],
            explainability_result={"explainability_risk": "Low"},
        )
        assert any("ROC-AUC" in r for r in risks)

    def test_high_bias_adds_attribute_risk(self, scorer):
        fairness = [{"attribute": "gender", "bias_level": "High",
                     "demographic_parity_difference": 0.30,
                     "disparate_impact_ratio": 0.55}]
        risks = scorer.generate_key_risks(30, fairness, [], {"explainability_risk": "Low"})
        assert any("gender" in r for r in risks)

    def test_pii_adds_risk(self, scorer):
        privacy = [{"column_name": "email", "severity": "High"}]
        risks = scorer.generate_key_risks(30, [], privacy, {"explainability_risk": "Low"})
        assert any("PII" in r or "email" in r for r in risks)

    def test_human_oversight_always_present(self, scorer):
        risks = scorer.generate_key_risks(20, [], [], {"explainability_risk": "Low"})
        assert any("human" in r.lower() or "oversight" in r.lower() for r in risks)
