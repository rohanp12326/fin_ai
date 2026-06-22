from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.evaluation_schema import FullEvaluationRequest
from app.services.evaluation_service import EvaluationService

router = APIRouter(prefix="/evaluations", tags=["Evaluations"])


@router.post("/run-full")
def run_full_evaluation(
    request: FullEvaluationRequest,
    db: Session = Depends(get_db),
):
    """
    Run the full Responsible AI evaluation pipeline:
    Fairness + Privacy + Explainability + Risk Scoring.
    """
    service = EvaluationService(db)
    return service.run_full_evaluation(
        model_run_id=request.model_run_id,
        sensitive_attributes=request.sensitive_attributes,
    )
