from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.schemas.risk_schema import RiskBreakdown  # noqa: F401 – re-exported for backwards compat


class FullEvaluationRequest(BaseModel):
    model_run_id: str
    sensitive_attributes: List[str] = []


class GroupMetrics(BaseModel):
    approval_rate: float
    rejection_rate: float
    false_positive_rate: float
    false_negative_rate: float
    count: int


class FairnessAttributeResult(BaseModel):
    attribute: str
    groups: Dict[str, GroupMetrics]
    demographic_parity_difference: float
    disparate_impact_ratio: float
    equal_opportunity_difference: float
    bias_level: str
    fairness_risk_score: float


class PrivacyFindingSchema(BaseModel):
    column_name: str
    risk_type: str
    severity: str
    recommendation: str


class ExplainabilityResult(BaseModel):
    top_features: List[Dict[str, Any]]
    explanation_summary: str
    explainability_risk: str
    shap_chart_url: Optional[str] = None


class FullEvaluationResponse(BaseModel):
    model_run_id: str
    performance_summary: Dict[str, Any]
    fairness_summary: Dict[str, Any]
    privacy_summary: Dict[str, Any]
    explainability_summary: ExplainabilityResult
    risk_summary: RiskBreakdown
    fairness_details: List[FairnessAttributeResult]
    privacy_details: List[PrivacyFindingSchema]
    key_risks: List[str]
    recommendations: List[str]
    risk_assessment_id: str
