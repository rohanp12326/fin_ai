import os
from datetime import datetime
from jinja2 import Environment, FileSystemLoader, select_autoescape
from app.core.config import REPORTS_DIR


TEMPLATE_DIR = os.path.dirname(__file__)

jinja_env = Environment(
    loader=FileSystemLoader(TEMPLATE_DIR),
    autoescape=select_autoescape(["html"]),
)


class GovernanceReportGenerator:
    """Builds report context dict and renders HTML → PDF."""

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
        """Convert HTML to PDF using WeasyPrint. Falls back to HTML if unavailable."""
        os.makedirs(REPORTS_DIR, exist_ok=True)
        pdf_path = os.path.join(REPORTS_DIR, f"{report_id}.pdf")
        html_path = os.path.join(REPORTS_DIR, f"{report_id}.html")

        # Always save HTML as backup
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html)

        try:
            from weasyprint import HTML
            HTML(string=html, base_url=REPORTS_DIR).write_pdf(pdf_path)
            return pdf_path
        except Exception:
            # Fallback: save HTML only
            return html_path
