import os
from datetime import datetime
from jinja2 import Environment, FileSystemLoader, select_autoescape
from app.core.config import REPORTS_DIR
from app.reports.pdf_renderer import PDFRenderer


TEMPLATE_DIR = os.path.dirname(__file__)

jinja_env = Environment(
    loader=FileSystemLoader(TEMPLATE_DIR),
    autoescape=select_autoescape(["html"]),
)


class GovernanceReportGenerator:
    """Builds report context dict and renders HTML → PDF via PDFRenderer."""

    def __init__(self):
        self._renderer = PDFRenderer()

    def build_report_context(
        self,
        model_run_id: str,
        model_type: str,
        dataset_summary: dict,
        performance: dict,
        fairness: dict,
        fairness_details: list,
        privacy_details: list,
        explainability: dict,
        risk_assessment: dict,
        key_risks: list,
        recommendations: list,
    ) -> dict:
        return {
            "title": "AI Governance Assessment Report for Credit-Risk Prediction Model",
            "model_run_id": model_run_id,
            "model_type": model_type,
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "dataset_summary": dataset_summary,
            "performance": performance,
            "fairness": fairness,
            "fairness_details": fairness_details,
            "privacy_details": privacy_details,
            "explainability": explainability,
            "risk_assessment": risk_assessment,
            "key_risks": key_risks,
            "recommendations": recommendations,
        }

    def render_html_report(self, context: dict) -> str:
        """Render Jinja2 template to HTML string."""
        template = jinja_env.get_template("report_template.html")
        return template.render(**context)

    def generate_pdf(self, html: str, report_id: str) -> str:
        """Delegate HTML → PDF conversion to PDFRenderer."""
        return self._renderer.render(html, REPORTS_DIR, report_id)
