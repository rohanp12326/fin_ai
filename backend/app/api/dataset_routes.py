from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.dataset_service import DatasetService

router = APIRouter(prefix="/datasets", tags=["Datasets"])


@router.post("/upload")
def upload_dataset(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Upload a CSV dataset, profile it, and detect sensitive/PII columns."""
    service = DatasetService(db)
    profile = service.upload_dataset(file)
    return profile


@router.get("/{dataset_id}/profile")
def get_dataset_profile(
    dataset_id: str,
    db: Session = Depends(get_db),
):
    """Retrieve the full profile of an uploaded dataset."""
    service = DatasetService(db)
    return service.get_dataset_profile(dataset_id)
