import pandas as pd
from sqlalchemy.orm import Session
from app.ml.preprocessing import PreprocessingEngine
from app.ml.model_registry import ModelRegistry
from app.ml.performance_evaluator import PerformanceEvaluator
from app.governance.fairness_evaluator import FairnessEvaluator
from app.governance.privacy_scanner import PrivacyScanner
from app.governance.explainability_engine import ExplainabilityEngine
from app.governance.risk_scorer import GovernanceRiskScorer
from app.governance.recommendation_engine import RecommendationEngine
from app.models.dataset_model import Dataset
from app.models.model_run_model import ModelRun
from app.models.fairness_model import FairnessResult
from app.models.privacy_model import PrivacyFinding as PrivacyFindingModel
from app.models.risk_model import RiskAssessment
from app.utils.file_utils import generate_id
from app.utils.json_utils import safe_json_dumps, safe_json_loads
from app.core.exceptions import ModelRunNotFound, DatasetNotFound


class EvaluationService:
    """
    Orchestrates the full Responsible AI evaluation:
    Fairness → Privacy → Explainability → Risk Scoring → Recommendations
    """

    def __init__(self, db: Session):
        self.db = db
        self.preprocessor = PreprocessingEngine()
        self.registry = ModelRegistry()
        self.evaluator = PerformanceEvaluator()
        self.fairness_engine = FairnessEvaluator()
        self.privacy_scanner = PrivacyScanner()
        self.explainability_engine = ExplainabilityEngine()
        self.risk_scorer = GovernanceRiskScorer()
        self.recommendation_engine = RecommendationEngine()

    def run_full_evaluation(
        self,
        model_run_id: str,
        sensitive_attributes: list[str],
    ) -> dict:
        """Run all governance evaluation modules and return full results."""
        # Load model run and dataset
        run = self.db.query(ModelRun).filter(ModelRun.id == model_run_id).first()
        if not run:
            raise ModelRunNotFound(model_run_id)

        dataset_row = self.db.query(Dataset).filter(Dataset.id == run.dataset_id).first()
        if not dataset_row:
            raise DatasetNotFound(run.dataset_id)

        # Use sensitive columns from training if not provided
        if not sensitive_attributes:
            sensitive_attributes = safe_json_loads(run.sensitive_columns_json) or []

        # Preprocess data (re-run to get original df)
        data = self.preprocessor.preprocess(
            file_path=dataset_row.file_path,
            target_column=run.target_column,
            sensitive_columns=sensitive_attributes,
            test_size=0.2,
        )

        # Load model and predict
        model = self.registry.load(model_run_id)
        y_pred = model.predict(data["X_test"])
        y_proba = None
        if hasattr(model, "predict_proba"):
            try:
                proba = model.predict_proba(data["X_test"])
                if proba.shape[1] >= 2:
                    y_proba = proba[:, 1]
            except Exception:
                pass

        # Performance metrics
        perf_metrics = self.evaluator.evaluate(data["y_test"], y_pred, y_proba)
        performance_risk = perf_metrics["performance_risk"]

        # ── Fairness ──────────────────────────────────────────────────────────
        # Align original df to test indices
        test_indices = data["X_test"].index
        df_orig_test = data["df_original"].loc[test_indices].reset_index(drop=True)

        valid_sensitive = [a for a in sensitive_attributes if a in df_orig_test.columns]
        fairness_results = self.fairness_engine.evaluate_fairness(
            df_orig_test,
            data["y_test"].values,
            y_pred,
            valid_sensitive,
        )
        fairness_risk = self.risk_scorer.calculate_fairness_risk(fairness_results)

        # Persist fairness results
        for fr in fairness_results:
            row = FairnessResult(
                id=generate_id("fr"),
                model_run_id=model_run_id,
                sensitive_attribute=fr["attribute"],
                group_metrics_json=safe_json_dumps(fr["groups"]),
                demographic_parity_difference=fr["demographic_parity_difference"],
                disparate_impact_ratio=fr["disparate_impact_ratio"],
                equal_opportunity_difference=fr["equal_opportunity_difference"],
                bias_level=fr["bias_level"],
                fairness_risk_score=fr["fairness_risk_score"],
            )
            self.db.add(row)

        # ── Privacy ───────────────────────────────────────────────────────────
        df_raw = pd.read_csv(dataset_row.file_path)
        privacy_findings = self.privacy_scanner.scan_dataset(df_raw)
        _, privacy_risk = self.privacy_scanner.classify_privacy_risk(privacy_findings)

        # ── Explainability ────────────────────────────────────────────────────
        global_expl = self.explainability_engine.generate_global_explanation(
            model, data["X_test"], data["feature_names"]
        )
        expl_risk_level, expl_risk_score = self.explainability_engine.classify_explainability_risk(
            global_expl["top_features"], sensitive_attributes
        )
        global_expl["explainability_risk"] = expl_risk_level

        # Generate SHAP chart
        shap_chart_path = self.explainability_engine.generate_shap_summary_plot(
            model, data["X_test"], data["feature_names"], model_run_id
        )
        global_expl["shap_chart_url"] = f"/api/charts/shap_{model_run_id}.png"

        # Save SHAP chart path to model run
        run.shap_chart_path = shap_chart_path
        self.db.add(run)

        # ── Risk Scoring ──────────────────────────────────────────────────────
        human_oversight_risk = self.risk_scorer.calculate_human_oversight_risk()
        risk_assessment = self.risk_scorer.calculate_final_score(
            performance_risk=performance_risk,
            fairness_risk=fairness_risk,
            explainability_risk=expl_risk_score,
            privacy_risk=privacy_risk,
            human_oversight_risk=human_oversight_risk,
        )

        key_risks = self.risk_scorer.generate_key_risks(
            performance_risk, fairness_results, privacy_findings, global_expl
        )
        recommendations = self.recommendation_engine.generate_recommendations(
            performance_risk=performance_risk,
            fairness_results=fairness_results,
            privacy_findings=privacy_findings,
            explainability_result=global_expl,
            final_risk_score=risk_assessment["final_risk_score"],
        )

        # Persist risk assessment
        risk_row = RiskAssessment(
            id=generate_id("ra"),
            model_run_id=model_run_id,
            performance_risk=performance_risk,
            fairness_risk=fairness_risk,
            explainability_risk=expl_risk_score,
            privacy_risk=privacy_risk,
            human_oversight_risk=human_oversight_risk,
            final_risk_score=risk_assessment["final_risk_score"],
            risk_level=risk_assessment["risk_level"],
            approval_status=risk_assessment["approval_status"],
            key_risks_json=safe_json_dumps(key_risks),
            recommendations_json=safe_json_dumps(recommendations),
        )
        self.db.add(risk_row)
        self.db.commit()

        return {
            "model_run_id": model_run_id,
            "performance_summary": perf_metrics,
            "fairness_summary": {
                "bias_level": max(
                    [fr["bias_level"] for fr in fairness_results],
                    key=lambda x: {"Low": 0, "Medium": 1, "High": 2}.get(x, 0),
                ) if fairness_results else "N/A",
                "sensitive_attributes_checked": valid_sensitive,
            },
            "privacy_summary": {
                "privacy_risk": self.privacy_scanner.classify_privacy_risk(privacy_findings)[0],
                "pii_columns": self.privacy_scanner.detect_pii_columns(df_raw.columns.tolist()),
            },
            "explainability_summary": global_expl,
            "risk_summary": risk_assessment,
            "fairness_details": fairness_results,
            "privacy_details": privacy_findings,
            "key_risks": key_risks,
            "recommendations": recommendations,
            "risk_assessment_id": risk_row.id,
        }
