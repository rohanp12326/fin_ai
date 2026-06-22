import numpy as np
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, confusion_matrix,
)
from app.core.constants import PERF_LOW_AUC, PERF_MEDIUM_AUC


class PerformanceEvaluator:
    """Calculates all model performance metrics."""

    def evaluate(self, y_true, y_pred, y_proba=None) -> dict:
        """
        Returns full performance metrics dict including confusion matrix.
        """
        acc = accuracy_score(y_true, y_pred)
        prec = precision_score(y_true, y_pred, zero_division=0)
        rec = recall_score(y_true, y_pred, zero_division=0)
        f1 = f1_score(y_true, y_pred, zero_division=0)

        roc_auc = 0.5
        if y_proba is not None:
            try:
                roc_auc = roc_auc_score(y_true, y_proba)
            except Exception:
                roc_auc = 0.5

        cm = self.calculate_confusion_matrix(y_true, y_pred)
        performance_risk = self.calculate_performance_risk(roc_auc)

        return {
            "accuracy": round(float(acc), 4),
            "precision": round(float(prec), 4),
            "recall": round(float(rec), 4),
            "f1_score": round(float(f1), 4),
            "roc_auc": round(float(roc_auc), 4),
            "confusion_matrix": cm,
            "performance_risk": performance_risk,
        }

    def calculate_confusion_matrix(self, y_true, y_pred) -> dict:
        """Return confusion matrix as dict with TN, FP, FN, TP keys."""
        try:
            cm = confusion_matrix(y_true, y_pred)
            if cm.shape == (2, 2):
                tn, fp, fn, tp = cm.ravel()
                fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
                fnr = fn / (fn + tp) if (fn + tp) > 0 else 0.0
                return {
                    "TN": int(tn), "FP": int(fp),
                    "FN": int(fn), "TP": int(tp),
                    "false_positive_rate": round(float(fpr), 4),
                    "false_negative_rate": round(float(fnr), 4),
                }
        except Exception:
            pass
        return {"TN": 0, "FP": 0, "FN": 0, "TP": 0,
                "false_positive_rate": 0.0, "false_negative_rate": 0.0}

    def calculate_roc_auc(self, y_true, y_proba) -> float:
        """Compute ROC-AUC score."""
        try:
            return float(roc_auc_score(y_true, y_proba))
        except Exception:
            return 0.5

    def calculate_performance_risk(self, roc_auc: float) -> float:
        """Map ROC-AUC to 0–100 performance risk score."""
        if roc_auc >= PERF_LOW_AUC:
            # Low risk: score 0–25
            ratio = (1.0 - roc_auc) / (1.0 - PERF_LOW_AUC)
            return round(ratio * 25, 1)
        elif roc_auc >= PERF_MEDIUM_AUC:
            # Medium risk: score 25–60
            ratio = (PERF_LOW_AUC - roc_auc) / (PERF_LOW_AUC - PERF_MEDIUM_AUC)
            return round(25 + ratio * 35, 1)
        else:
            # High risk: score 60–100
            ratio = max(0, (PERF_MEDIUM_AUC - roc_auc) / PERF_MEDIUM_AUC)
            return round(60 + ratio * 40, 1)
