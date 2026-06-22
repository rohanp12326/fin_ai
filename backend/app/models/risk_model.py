from sqlalchemy import Column, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.db.database import Base


class RiskAssessment(Base):
    __tablename__ = "risk_assessments"

    id = Column(String, primary_key=True, index=True)
    model_run_id = Column(String, ForeignKey("model_runs.id"), nullable=False)
    performance_risk = Column(Float)
    fairness_risk = Column(Float)
    explainability_risk = Column(Float)
    privacy_risk = Column(Float)
    human_oversight_risk = Column(Float)
    final_risk_score = Column(Float)
    risk_level = Column(String)         # Low / Medium / High
    approval_status = Column(String)    # Approved / Approved with Conditions / Not Recommended
    key_risks_json = Column(Text)       # JSON list of risk description strings
    recommendations_json = Column(Text) # JSON list of recommendation strings
    created_at = Column(DateTime(timezone=True), server_default=func.now())
