"""
Risk assessment Pydantic schemas – extracted per LLD §3.
"""
from pydantic import BaseModel


class RiskBreakdown(BaseModel):
    performance_risk: float
    fairness_risk: float
    explainability_risk: float
    privacy_risk: float
    human_oversight_risk: float
    final_risk_score: float
    risk_level: str
    approval_status: str
