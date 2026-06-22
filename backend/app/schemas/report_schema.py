from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ReportGenerateRequest(BaseModel):
    model_run_id: str


class ReportGenerateResponse(BaseModel):
    report_id: str
    report_title: str
    risk_level: str
    approval_status: str
    final_risk_score: float
    download_url: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
