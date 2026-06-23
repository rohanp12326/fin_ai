"""
DashboardService – aggregates model run, risk, and fairness data
for the dashboard endpoint (LLD §3 services folder).
"""
from sqlalchemy.orm import Session
from app.models.model_run_model import ModelRun
from app.models.risk_model import RiskAssessment
from app.models.fairness_model import FairnessResult
from app.core.exceptions import ModelRunNotFound
from app.utils.json_utils import safe_json_loads
from app.core.config import CHARTS_DIR
import os


class DashboardService:
    """Builds the aggregated dashboard payload for a given model run."""

    def __init__(self, db: Session):
        self.db = db

    def get_dashboard(self, model_run_id: str) -> dict:
        """Return full dashboard summary for a model run."""
        run = self.db.query(ModelRun).filter(ModelRun.id == model_run_id).first()
        if not run:
            raise ModelRunNotFound(model_run_id)

        risk_row = (
            self.db.query(RiskAssessment)
            .filter(RiskAssessment.model_run_id == model_run_id)
            .order_by(RiskAssessment.created_at.desc())
            .first()
        )

        fairness_rows = (
            self.db.query(FairnessResult)
            .filter(FairnessResult.model_run_id == model_run_id)
            .all()
        )

        fairness_summary = [
            {
                "attribute": fr.sensitive_attribute,
                "bias_level": fr.bias_level,
                "demographic_parity_difference": fr.demographic_parity_difference,
                "disparate_impact_ratio": fr.disparate_impact_ratio,
                "equal_opportunity_difference": fr.equal_opportunity_difference,
                "fairness_risk_score": fr.fairness_risk_score,
                "groups": safe_json_loads(fr.group_metrics_json),
            }
            for fr in fairness_rows
        ]

        risk_payload = None
        if risk_row:
            risk_payload = {
                "performance_risk": risk_row.performance_risk,
                "fairness_risk": risk_row.fairness_risk,
                "explainability_risk": risk_row.explainability_risk,
                "privacy_risk": risk_row.privacy_risk,
                "human_oversight_risk": risk_row.human_oversight_risk,
                "final_risk_score": risk_row.final_risk_score,
                "risk_level": risk_row.risk_level,
                "approval_status": risk_row.approval_status,
                "key_risks": safe_json_loads(risk_row.key_risks_json) or [],
                "recommendations": safe_json_loads(risk_row.recommendations_json) or [],
            }

        # Build chart URL dict (only include charts that actually exist on disk)
        chart_urls = self._build_chart_urls(model_run_id)

        return {
            "model_run_id": run.id,
            "model_type": run.model_type,
            "target_column": run.target_column,
            "sensitive_columns": safe_json_loads(run.sensitive_columns_json) or [],
            "performance": {
                "accuracy": run.accuracy,
                "precision": run.precision_score,
                "recall": run.recall,
                "f1_score": run.f1_score,
                "roc_auc": run.roc_auc,
                "confusion_matrix": safe_json_loads(run.confusion_matrix_json),
            },
            "top_features": safe_json_loads(run.top_features_json) or [],
            "fairness": fairness_summary,
            "risk": risk_payload,
            "chart_urls": chart_urls,
            "created_at": run.created_at,
        }

    # ── helpers ────────────────────────────────────────────────────────────────

    def _build_chart_urls(self, model_run_id: str) -> dict:
        """Return chart URLs for charts that actually exist on disk."""
        candidates = {
            "shap": f"shap_{model_run_id}.png",
            "confusion_matrix": f"cm_{model_run_id}.png",
            "feature_importance": f"fi_{model_run_id}.png",
        }
        return {
            key: f"/api/charts/{filename}"
            for key, filename in candidates.items()
            if os.path.exists(os.path.join(CHARTS_DIR, filename))
        }
