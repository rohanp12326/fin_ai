from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os
from app.db.session import get_db
from app.services.dashboard_service import DashboardService
from app.core.config import CHARTS_DIR

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/{model_run_id}")
def get_dashboard(
    model_run_id: str,
    db: Session = Depends(get_db),
):
    """Return aggregated dashboard summary for a model run."""
    service = DashboardService(db)
    return service.get_dashboard(model_run_id)


@router.get("/charts/{filename}")
def serve_chart(filename: str):
    """Serve chart images from the charts storage directory."""
    path = os.path.join(CHARTS_DIR, filename)
    if not os.path.exists(path):
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"Chart not found: {filename}")
    return FileResponse(path=path, media_type="image/png")
