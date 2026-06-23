"""
Unit tests for FairnessEvaluator – demographic parity, disparate impact,
equal opportunity, and bias level classification.
"""
import pytest
import numpy as np
import pandas as pd
from app.governance.fairness_evaluator import FairnessEvaluator


@pytest.fixture
def evaluator():
    return FairnessEvaluator()


def _make_balanced_df(n=200):
    """Return a DataFrame where 'gender' has equal-sized M/F groups."""
    genders = ["M"] * (n // 2) + ["F"] * (n // 2)
    return pd.DataFrame({"gender": genders})


class TestDemographicParity:
    def test_zero_parity_when_rates_equal(self, evaluator):
        """DPD should be 0 when both groups have the same approval rate."""
        group_metrics = {
            "M": {"approval_rate": 0.6, "rejection_rate": 0.4, "false_positive_rate": 0.1, "false_negative_rate": 0.2, "count": 100},
            "F": {"approval_rate": 0.6, "rejection_rate": 0.4, "false_positive_rate": 0.1, "false_negative_rate": 0.2, "count": 100},
        }
        dpd = evaluator._demographic_parity_difference(group_metrics)
        assert dpd == pytest.approx(0.0, abs=1e-6)

    def test_high_parity_difference(self, evaluator):
        """DPD should reflect a big difference in approval rates."""
        group_metrics = {
            "M": {"approval_rate": 0.80, "rejection_rate": 0.20, "false_positive_rate": 0.05, "false_negative_rate": 0.10, "count": 100},
            "F": {"approval_rate": 0.40, "rejection_rate": 0.60, "false_positive_rate": 0.05, "false_negative_rate": 0.30, "count": 100},
        }
        dpd = evaluator._demographic_parity_difference(group_metrics)
        assert dpd == pytest.approx(0.40, abs=1e-6)


class TestDisparateImpact:
    def test_perfect_impact(self, evaluator):
        """DIR = 1.0 when both groups have the same approval rate."""
        group_metrics = {
            "M": {"approval_rate": 0.7, "rejection_rate": 0.3, "false_positive_rate": 0.0, "false_negative_rate": 0.0, "count": 100},
            "F": {"approval_rate": 0.7, "rejection_rate": 0.3, "false_positive_rate": 0.0, "false_negative_rate": 0.0, "count": 100},
        }
        dir_ratio = evaluator._disparate_impact_ratio(group_metrics)
        assert dir_ratio == pytest.approx(1.0, abs=1e-6)

    def test_disparate_impact_below_threshold(self, evaluator):
        """DIR < 0.8 should reflect disadvantaged minority group."""
        group_metrics = {
            "M": {"approval_rate": 0.80, "rejection_rate": 0.20, "false_positive_rate": 0.05, "false_negative_rate": 0.05, "count": 100},
            "F": {"approval_rate": 0.50, "rejection_rate": 0.50, "false_positive_rate": 0.05, "false_negative_rate": 0.15, "count": 100},
        }
        dir_ratio = evaluator._disparate_impact_ratio(group_metrics)
        assert dir_ratio == pytest.approx(0.50 / 0.80, abs=1e-4)
        assert dir_ratio < 0.80  # Medium/High bias threshold


class TestBiasLevelClassification:
    def test_low_bias(self, evaluator):
        assert evaluator._classify_bias_level(dpd=0.05, dir_ratio=0.92) == "Low"

    def test_medium_bias_by_dpd(self, evaluator):
        assert evaluator._classify_bias_level(dpd=0.15, dir_ratio=0.85) == "Medium"

    def test_medium_bias_by_dir(self, evaluator):
        assert evaluator._classify_bias_level(dpd=0.08, dir_ratio=0.70) == "Medium"

    def test_high_bias_by_dpd(self, evaluator):
        assert evaluator._classify_bias_level(dpd=0.25, dir_ratio=0.75) == "High"

    def test_high_bias_by_dir(self, evaluator):
        assert evaluator._classify_bias_level(dpd=0.05, dir_ratio=0.50) == "High"


class TestEvaluateFairness:
    def test_full_fairness_evaluation(self, evaluator):
        """End-to-end fairness evaluation should produce valid result dict."""
        n = 200
        df = _make_balanced_df(n)
        y_true = np.array([1] * 100 + [0] * 100)
        # Predictions favor 'M' group: approve 80% M, 50% F
        y_pred = np.array([1] * 80 + [0] * 20 + [1] * 50 + [0] * 50)

        results = evaluator.evaluate_fairness(df, y_true, y_pred, ["gender"])
        assert len(results) == 1
        result = results[0]
        assert result["attribute"] == "gender"
        assert "demographic_parity_difference" in result
        assert "disparate_impact_ratio" in result
        assert "equal_opportunity_difference" in result
        assert result["bias_level"] in ("Low", "Medium", "High")
        assert 0 <= result["fairness_risk_score"] <= 100

    def test_missing_attribute_skipped(self, evaluator):
        """Attributes not in df should be silently skipped."""
        df = pd.DataFrame({"age": [25, 30, 35]})
        results = evaluator.evaluate_fairness(df, [1, 0, 1], [1, 0, 0], ["nonexistent"])
        assert results == []
