from sqlalchemy import Column, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.db.database import Base


class FairnessResult(Base):
    __tablename__ = "fairness_results"

    id = Column(String, primary_key=True, index=True)
    model_run_id = Column(String, ForeignKey("model_runs.id"), nullable=False)
    sensitive_attribute = Column(String, nullable=False)
    group_metrics_json = Column(Text)                    # JSON per-group stats
    demographic_parity_difference = Column(Float)
    disparate_impact_ratio = Column(Float)
    equal_opportunity_difference = Column(Float)
    bias_level = Column(String)                          # Low / Medium / High
    fairness_risk_score = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
