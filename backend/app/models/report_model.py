from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.db.database import Base


class GovernanceReport(Base):
    __tablename__ = "governance_reports"

    id = Column(String, primary_key=True, index=True)
    model_run_id = Column(String, ForeignKey("model_runs.id"), nullable=False)
    risk_assessment_id = Column(String, ForeignKey("risk_assessments.id"), nullable=False)
    report_title = Column(String)
    report_path = Column(String)    # Path to generated PDF
    report_json = Column(Text)      # Full report context as JSON
    created_at = Column(DateTime(timezone=True), server_default=func.now())
