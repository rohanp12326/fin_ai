import os
from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.report_schema import ReportGenerateRequest
from app.services.report_service import ReportService
from app.models.report_model import GovernanceReport
from app.core.exceptions import ReportNotFound

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.post("/generate")
def generate_report(
    request: ReportGenerateRequest,
    db: Session = Depends(get_db),
):
    """Generate an AI Governance PDF report for a completed model evaluation."""
    service = ReportService(db)
    return service.generate_report(request.model_run_id)


@router.get("/{report_id}/download")
def download_report(
    report_id: str,
    db: Session = Depends(get_db),
):
    """Download the generated governance report (PDF or HTML)."""
    report = db.query(GovernanceReport).filter(GovernanceReport.id == report_id).first()
    if not report or not report.report_path:
        raise ReportNotFound(report_id)

    path = report.report_path
    if not os.path.exists(path):
        raise ReportNotFound(report_id)

    media_type = "application/pdf" if path.endswith(".pdf") else "text/html"
    filename = f"governance_report_{report_id}{'.pdf' if path.endswith('.pdf') else '.html'}"
    return FileResponse(path=path, media_type=media_type, filename=filename)


@router.get("/{report_id}/info")
def get_report_info(
    report_id: str,
    db: Session = Depends(get_db),
):
    """Get metadata for a generated report."""
    report = db.query(GovernanceReport).filter(GovernanceReport.id == report_id).first()
    if not report:
        raise ReportNotFound(report_id)
    return {
        "report_id": report.id,
        "model_run_id": report.model_run_id,
        "report_title": report.report_title,
        "report_path": report.report_path,
        "download_url": f"/api/reports/{report.id}/download",
        "created_at": report.created_at,
    }
