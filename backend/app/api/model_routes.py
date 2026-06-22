from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.model_schema import ModelTrainingRequest
from app.services.model_service import ModelService

router = APIRouter(prefix="/models", tags=["Models"])


@router.post("/train")
def train_model(
    request: ModelTrainingRequest,
    db: Session = Depends(get_db),
):
    """
    Train an ML model on the specified dataset.
    Returns model run ID and performance metrics.
    """
    service = ModelService(db)
    return service.train_model(
        dataset_id=request.dataset_id,
        target_column=request.target_column,
        model_type=request.model_type,
        sensitive_columns=request.sensitive_columns,
        test_size=request.test_size,
    )


@router.get("/{model_run_id}/info")
def get_model_info(
    model_run_id: str,
    db: Session = Depends(get_db),
):
    """Get basic information about a model run."""
    from app.models.model_run_model import ModelRun
    from app.core.exceptions import ModelRunNotFound
    from app.utils.json_utils import safe_json_loads

    run = db.query(ModelRun).filter(ModelRun.id == model_run_id).first()
    if not run:
        raise ModelRunNotFound(model_run_id)

    return {
        "model_run_id": run.id,
        "dataset_id": run.dataset_id,
        "model_type": run.model_type,
        "target_column": run.target_column,
        "sensitive_columns": safe_json_loads(run.sensitive_columns_json) or [],
        "train_rows": run.train_rows,
        "test_rows": run.test_rows,
        "metrics": {
            "accuracy": run.accuracy,
            "precision": run.precision_score,
            "recall": run.recall,
            "f1_score": run.f1_score,
            "roc_auc": run.roc_auc,
        },
        "confusion_matrix": safe_json_loads(run.confusion_matrix_json),
        "top_features": safe_json_loads(run.top_features_json),
        "created_at": run.created_at,
    }
