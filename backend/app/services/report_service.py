from sqlalchemy.orm import Session
from app.models.model_run_model import ModelRun
from app.models.dataset_model import Dataset
from app.models.fairness_model import FairnessResult
from app.models.privacy_model import PrivacyFinding as PrivacyFindingModel
from app.models.risk_model import RiskAssessment
from app.models.report_model import GovernanceReport
from app.reports.report_generator import GovernanceReportGenerator
from app.utils.file_utils import generate_id
from app.utils.json_utils import safe_json_loads, safe_json_dumps
from app.core.exceptions import ModelRunNotFound


class ReportService:
    """Assembles report context from DB and generates PDF."""

    def __init__(self, db: Session):
        self.db = db
        self.generator = GovernanceReportGenerator()

    def generate_report(self, model_run_id: str) -> dict:
        """Build full governance report for a model run."""
        run = self.db.query(ModelRun).filter(ModelRun.id == model_run_id).first()
        if not run:
            raise ModelRunNotFound(model_run_id)

        dataset = self.db.query(Dataset).filter(Dataset.id == run.dataset_id).first()

        # Load fairness results
        fairness_rows = (
            self.db.query(FairnessResult)
            .filter(FairnessResult.model_run_id == model_run_id)
            .all()
        )
        fairness_details = []
        for fr in fairness_rows:
            fairness_details.append({
                "attribute": fr.sensitive_attribute,
                "groups": safe_json_loads(fr.group_metrics_json),
                "demographic_parity_difference": fr.demographic_parity_difference or 0,
                "disparate_impact_ratio": fr.disparate_impact_ratio or 0,
                "equal_opportunity_difference": fr.equal_opportunity_difference or 0,
                "bias_level": fr.bias_level or "N/A",
                "fairness_risk_score": fr.fairness_risk_score or 50,
            })

        # Load privacy findings
        privacy_rows = (
            self.db.query(PrivacyFindingModel)
            .filter(PrivacyFindingModel.dataset_id == run.dataset_id)
            .all()
        )
        privacy_details = [
            {
                "column_name": p.column_name,
                "risk_type": p.risk_type,
                "severity": p.severity,
                "recommendation": p.recommendation,
            }
            for p in privacy_rows
        ]

        # Load risk assessment (latest)
        risk_row = (
            self.db.query(RiskAssessment)
            .filter(RiskAssessment.model_run_id == model_run_id)
            .order_by(RiskAssessment.created_at.desc())
            .first()
        )
        if not risk_row:
            raise Exception("Risk assessment not found. Run evaluation first.")

        risk_assessment = {
            "performance_risk": risk_row.performance_risk or 0,
            "fairness_risk": risk_row.fairness_risk or 0,
            "explainability_risk": risk_row.explainability_risk or 0,
            "privacy_risk": risk_row.privacy_risk or 0,
            "human_oversight_risk": risk_row.human_oversight_risk or 70,
            "final_risk_score": risk_row.final_risk_score or 0,
            "risk_level": risk_row.risk_level or "Unknown",
            "approval_status": risk_row.approval_status or "Not Recommended",
        }
        key_risks = safe_json_loads(risk_row.key_risks_json) or []
        recommendations = safe_json_loads(risk_row.recommendations_json) or []

        # Build dataset summary
        dataset_summary = {
            "filename": dataset.original_filename if dataset else "Unknown",
            "rows": dataset.row_count or 0,
            "columns": dataset.column_count or 0,
            "sensitive_columns": safe_json_loads(dataset.sensitive_columns_json) if dataset else [],
            "pii_columns": safe_json_loads(dataset.pii_columns_json) if dataset else [],
            "missing_values": safe_json_loads(dataset.missing_values_json) if dataset else {},
        }

        # Build performance summary
        performance = {
            "accuracy": run.accuracy or 0,
            "precision": run.precision_score or 0,
            "recall": run.recall or 0,
            "f1_score": run.f1_score or 0,
            "roc_auc": run.roc_auc or 0,
            "confusion_matrix": safe_json_loads(run.confusion_matrix_json) or {},
        }

        # Build explainability summary
        top_features = safe_json_loads(run.top_features_json) or []
        expl_risk = "Low"
        if risk_row.explainability_risk and risk_row.explainability_risk > 60:
            expl_risk = "High"
        elif risk_row.explainability_risk and risk_row.explainability_risk > 30:
            expl_risk = "Medium"
        explainability = {
            "top_features": top_features[:10],
            "explanation_summary": f"The model primarily relies on: {', '.join([f['feature'] for f in top_features[:3]])}.",
            "explainability_risk": expl_risk,
        }

        # Build fairness summary
        bias_levels = [fr["bias_level"] for fr in fairness_details]
        worst_bias = "N/A"
        if bias_levels:
            level_map = {"Low": 0, "Medium": 1, "High": 2}
            worst_bias = max(bias_levels, key=lambda x: level_map.get(x, 0))
        fairness = {
            "bias_level": worst_bias,
            "sensitive_attributes_checked": [fr["attribute"] for fr in fairness_details],
        }

        # Build context and generate report
        report_id = generate_id("rep")
        context = self.generator.build_report_context(
            model_run_id=model_run_id,
            model_type=run.model_type,
            dataset_summary=dataset_summary,
            performance=performance,
            fairness=fairness,
            fairness_details=fairness_details,
            privacy_details=privacy_details,
            explainability=explainability,
            risk_assessment=risk_assessment,
            key_risks=key_risks,
            recommendations=recommendations,
        )

        html = self.generator.render_html_report(context)
        report_path = self.generator.generate_pdf(html, report_id)

        # Persist report metadata
        report_row = GovernanceReport(
            id=report_id,
            model_run_id=model_run_id,
            risk_assessment_id=risk_row.id,
            report_title=context["title"],
            report_path=report_path,
            report_json=safe_json_dumps(context),
        )
        self.db.add(report_row)
        self.db.commit()

        ext = ".pdf" if report_path.endswith(".pdf") else ".html"
        return {
            "report_id": report_id,
            "report_title": context["title"],
            "risk_level": risk_assessment["risk_level"],
            "approval_status": risk_assessment["approval_status"],
            "final_risk_score": risk_assessment["final_risk_score"],
            "download_url": f"/api/reports/{report_id}/download",
        }
