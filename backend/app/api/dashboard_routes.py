from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os
from app.db.session import get_db
from app.models.model_run_model import ModelRun
from app.models.risk_model import RiskAssessment
from app.models.fairness_model import FairnessResult
from app.core.exceptions import ModelRunNotFound
from app.utils.json_utils import safe_json_loads
from app.core.config import CHARTS_DIR

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/{model_run_id}")
def get_dashboard(
    model_run_id: str,
    db: Session = Depends(get_db),
):
    """Return aggregated dashboard summary for a model run."""
    run = db.query(ModelRun).filter(ModelRun.id == model_run_id).first()
    if not run:
        raise ModelRunNotFound(model_run_id)

    risk_row = (
        db.query(RiskAssessment)
        .filter(RiskAssessment.model_run_id == model_run_id)
        .order_by(RiskAssessment.created_at.desc())
        .first()
    )

    fairness_rows = (
        db.query(FairnessResult)
        .filter(FairnessResult.model_run_id == model_run_id)
        .all()
    )

    fairness_summary = []
    for fr in fairness_rows:
        fairness_summary.append({
            "attribute": fr.sensitive_attribute,
            "bias_level": fr.bias_level,
            "demographic_parity_difference": fr.demographic_parity_difference,
            "disparate_impact_ratio": fr.disparate_impact_ratio,
            "groups": safe_json_loads(fr.group_metrics_json),
        })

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
        "risk": {
            "performance_risk": risk_row.performance_risk if risk_row else None,
            "fairness_risk": risk_row.fairness_risk if risk_row else None,
            "explainability_risk": risk_row.explainability_risk if risk_row else None,
            "privacy_risk": risk_row.privacy_risk if risk_row else None,
            "human_oversight_risk": risk_row.human_oversight_risk if risk_row else None,
            "final_risk_score": risk_row.final_risk_score if risk_row else None,
            "risk_level": risk_row.risk_level if risk_row else None,
            "approval_status": risk_row.approval_status if risk_row else None,
            "key_risks": safe_json_loads(risk_row.key_risks_json) if risk_row else [],
            "recommendations": safe_json_loads(risk_row.recommendations_json) if risk_row else [],
        } if risk_row else None,
        "chart_urls": {
            "shap": f"/api/charts/shap_{model_run_id}.png",
            "confusion_matrix": f"/api/charts/cm_{model_run_id}.png",
            "feature_importance": f"/api/charts/fi_{model_run_id}.png",
        },
        "created_at": run.created_at,
    }


@router.get("/charts/{filename}")
def serve_chart(filename: str):
    """Serve chart images from the charts storage directory."""
    path = os.path.join(CHARTS_DIR, filename)
    if not os.path.exists(path):
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"Chart not found: {filename}")
    return FileResponse(path=path, media_type="image/png")
