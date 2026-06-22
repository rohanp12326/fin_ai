import pandas as pd
import numpy as np
from typing import List, Dict, Any
from app.core.constants import (
    FAIRNESS_LOW_DPD, FAIRNESS_HIGH_DPD,
    FAIRNESS_LOW_DIR, FAIRNESS_HIGH_DIR,
)


class FairnessEvaluator:
    """
    Evaluates model fairness across sensitive demographic attributes.
    Computes demographic parity, disparate impact, equal opportunity,
    and group-wise approval/rejection rates.
    """

    def evaluate_fairness(
        self,
        df_original: pd.DataFrame,
        y_true,
        y_pred,
        sensitive_attributes: List[str],
    ) -> List[Dict[str, Any]]:
        """
        Main entry: evaluate fairness for all sensitive attributes.
        Returns a list of per-attribute results.
        """
        results = []
        y_true_arr = np.array(y_true)
        y_pred_arr = np.array(y_pred)

        for attr in sensitive_attributes:
            if attr not in df_original.columns:
                continue
            result = self._evaluate_attribute(
                df_original, y_true_arr, y_pred_arr, attr
            )
            results.append(result)
        return results

    def _evaluate_attribute(
        self,
        df: pd.DataFrame,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        attribute: str,
    ) -> Dict[str, Any]:
        """Compute all fairness metrics for a single sensitive attribute."""
        groups = df[attribute].unique()
        group_metrics = {}

        for group_val in groups:
            mask = df[attribute].values == group_val
            if mask.sum() == 0:
                continue
            gt = y_true[mask]
            gp = y_pred[mask]

            tp = int(((gt == 1) & (gp == 1)).sum())
            tn = int(((gt == 0) & (gp == 0)).sum())
            fp = int(((gt == 0) & (gp == 1)).sum())
            fn = int(((gt == 1) & (gp == 0)).sum())

            total = len(gt)
            approval_rate = round(float((gp == 1).sum() / total), 4) if total > 0 else 0.0
            rejection_rate = round(1 - approval_rate, 4)
            fpr = round(fp / (fp + tn), 4) if (fp + tn) > 0 else 0.0
            fnr = round(fn / (fn + tp), 4) if (fn + tp) > 0 else 0.0

            group_metrics[str(group_val)] = {
                "approval_rate": approval_rate,
                "rejection_rate": rejection_rate,
                "false_positive_rate": fpr,
                "false_negative_rate": fnr,
                "count": total,
            }

        dpd = self._demographic_parity_difference(group_metrics)
        dir_ratio = self._disparate_impact_ratio(group_metrics)
        eod = self._equal_opportunity_difference(df, y_true, y_pred, attribute)
        bias_level = self._classify_bias_level(dpd, dir_ratio)
        fairness_risk_score = self._bias_to_risk_score(bias_level)

        return {
            "attribute": attribute,
            "groups": group_metrics,
            "demographic_parity_difference": round(dpd, 4),
            "disparate_impact_ratio": round(dir_ratio, 4),
            "equal_opportunity_difference": round(eod, 4),
            "bias_level": bias_level,
            "fairness_risk_score": fairness_risk_score,
        }

    def _demographic_parity_difference(self, group_metrics: Dict) -> float:
        """Max approval rate difference across groups."""
        rates = [v["approval_rate"] for v in group_metrics.values()]
        return max(rates) - min(rates) if len(rates) >= 2 else 0.0

    def _disparate_impact_ratio(self, group_metrics: Dict) -> float:
        """Min approval rate / Max approval rate."""
        rates = [v["approval_rate"] for v in group_metrics.values()]
        if not rates or max(rates) == 0:
            return 1.0
        return round(min(rates) / max(rates), 4)

    def _equal_opportunity_difference(
        self,
        df: pd.DataFrame,
        y_true: np.ndarray,
        y_pred: np.ndarray,
        attribute: str,
    ) -> float:
        """Difference in true positive rates (recall) across groups."""
        groups = df[attribute].unique()
        tprs = []
        for group_val in groups:
            mask = df[attribute].values == group_val
            gt = y_true[mask]
            gp = y_pred[mask]
            positives = gt == 1
            if positives.sum() == 0:
                continue
            tpr = (gp[positives] == 1).sum() / positives.sum()
            tprs.append(float(tpr))
        return max(tprs) - min(tprs) if len(tprs) >= 2 else 0.0

    def _classify_bias_level(self, dpd: float, dir_ratio: float) -> str:
        """Classify bias level based on DPD and DIR thresholds from LLD."""
        if dpd > FAIRNESS_HIGH_DPD or dir_ratio < FAIRNESS_HIGH_DIR:
            return "High"
        elif dpd > FAIRNESS_LOW_DPD or dir_ratio < FAIRNESS_LOW_DIR:
            return "Medium"
        return "Low"

    def _bias_to_risk_score(self, bias_level: str) -> float:
        """Convert bias level to 0–100 risk score."""
        return {"Low": 20.0, "Medium": 55.0, "High": 90.0}.get(bias_level, 50.0)

    def aggregate_fairness_risk(self, results: List[Dict]) -> float:
        """Average fairness risk across all sensitive attributes."""
        if not results:
            return 50.0
        scores = [r["fairness_risk_score"] for r in results]
        return round(sum(scores) / len(scores), 1)
