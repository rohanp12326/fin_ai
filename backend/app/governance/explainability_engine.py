import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from typing import List, Dict, Any
from app.core.config import CHARTS_DIR
from app.core.constants import SENSITIVE_KEYWORDS, PROXY_KEYWORDS


class ExplainabilityEngine:
    """
    Generates SHAP-based global and local explanations for ML models.
    Falls back to sklearn feature_importances_ when SHAP fails.
    """

    def generate_global_explanation(
        self, model, X_test, feature_names: List[str]
    ) -> Dict[str, Any]:
        """
        Compute global feature importances using SHAP TreeExplainer or fallback.
        Returns top features sorted by mean |SHAP value|.
        """
        shap_values = None
        try:
            import shap
            # Tree-based models
            if hasattr(model, "estimators_") or hasattr(model, "tree_"):
                explainer = shap.TreeExplainer(model)
                raw = explainer.shap_values(X_test)
                if isinstance(raw, list):
                    shap_values = np.abs(raw[1])
                else:
                    shap_values = np.abs(raw)
            else:
                explainer = shap.LinearExplainer(
                    model, X_test, feature_dependence="independent"
                )
                raw = explainer.shap_values(X_test)
                shap_values = np.abs(raw)
        except Exception:
            shap_values = None

        return self._build_explanation(model, X_test, feature_names, shap_values)

    def _build_explanation(
        self, model, X_test, feature_names: List[str], shap_values
    ) -> Dict[str, Any]:
        """Build top-features list from SHAP values or sklearn importances."""
        feature_names_list = list(feature_names)

        # Try to compute mean absolute SHAP values (handle any dimensionality)
        mean_abs: np.ndarray | None = None
        if shap_values is not None:
            try:
                sv = np.array(shap_values)
                # Collapse to 2D (samples x features) if needed
                if sv.ndim == 3:
                    # shape (n_classes, n_samples, n_features) or (n_samples, n_features, n_classes)
                    # Take the last class slice that matches n_features
                    n_features = len(feature_names_list)
                    if sv.shape[0] == n_features:
                        sv = sv.T  # now (n_samples, n_features, n_classes) → pick class 1
                    if sv.ndim == 3 and sv.shape[2] == 1:
                        sv = sv[:, :, 0]
                    elif sv.ndim == 3:
                        sv = sv[:, :, 1] if sv.shape[2] > 1 else sv[:, :, 0]
                if sv.ndim == 2:
                    mean_abs = np.mean(np.abs(sv), axis=0)
                elif sv.ndim == 1:
                    mean_abs = np.abs(sv)
            except Exception:
                mean_abs = None

        # Fallbacks
        if mean_abs is None or len(mean_abs) != len(feature_names_list):
            if hasattr(model, "feature_importances_"):
                mean_abs = np.array(model.feature_importances_, dtype=float)
            elif hasattr(model, "coef_"):
                mean_abs = np.abs(np.array(model.coef_[0], dtype=float))
            else:
                mean_abs = np.ones(len(feature_names_list))

        mean_abs = np.array(mean_abs, dtype=float).flatten()
        # Trim or pad if length mismatch
        if len(mean_abs) != len(feature_names_list):
            if hasattr(model, "feature_importances_"):
                mean_abs = np.array(model.feature_importances_, dtype=float)
            else:
                mean_abs = np.ones(len(feature_names_list))

        indices = np.argsort(mean_abs)[::-1]
        top_features = [
            {
                "feature": feature_names_list[int(i)],
                "importance": round(float(mean_abs[int(i)]), 4),
            }
            for i in indices[:15]
            if int(i) < len(feature_names_list)
        ]
        top_names = [f["feature"] for f in top_features[:5]]
        summary = (
            f"The model mainly depends on: {', '.join(top_names[:3])}. "
            f"These features have the highest influence on predictions."
        )
        return {
            "top_features": top_features,
            "explanation_summary": summary,
        }

    def generate_shap_summary_plot(
        self, model, X_test, feature_names: List[str], model_run_id: str
    ) -> str:
        """
        Save a SHAP summary (beeswarm or bar) plot as PNG.
        Falls back to a feature importance bar chart if SHAP fails.
        """
        output_path = os.path.join(CHARTS_DIR, f"shap_{model_run_id}.png")
        os.makedirs(CHARTS_DIR, exist_ok=True)

        try:
            import shap
            if hasattr(model, "estimators_") or hasattr(model, "tree_"):
                explainer = shap.TreeExplainer(model)
                sv = explainer.shap_values(X_test)
                if isinstance(sv, list):
                    sv = sv[1]
            else:
                explainer = shap.LinearExplainer(
                    model, X_test, feature_dependence="independent"
                )
                sv = explainer.shap_values(X_test)

            import pandas as pd
            X_df = (
                X_test
                if hasattr(X_test, "columns")
                else pd.DataFrame(X_test, columns=feature_names)
            )
            plt.figure(figsize=(8, 5))
            plt.style.use("dark_background")
            shap.summary_plot(sv, X_df, show=False, max_display=12, plot_type="bar")
            plt.tight_layout()
            plt.savefig(output_path, dpi=120, bbox_inches="tight", facecolor="#0f172a")
            plt.close()
        except Exception:
            # Fallback: simple bar chart
            from app.utils.chart_utils import save_feature_importance_chart
            explanation = self.generate_global_explanation(model, X_test, feature_names)
            save_feature_importance_chart(explanation["top_features"], output_path)

        return output_path

    def classify_explainability_risk(
        self, top_features: List[Dict[str, Any]], sensitive_columns: List[str]
    ) -> tuple[str, float]:
        """
        Classify explainability risk based on whether sensitive/proxy features
        appear in the top 5 most important features.
        """
        top5 = [f["feature"].lower() for f in top_features[:5]]
        sensitive_lower = [s.lower() for s in sensitive_columns]

        # High: sensitive features dominate
        if any(
            any(s in feat for s in sensitive_lower) for feat in top5
        ):
            return "High", 80.0

        # Medium: proxy features present
        if any(
            any(p in feat for p in PROXY_KEYWORDS) for feat in top5
        ):
            return "Medium", 50.0

        return "Low", 20.0
