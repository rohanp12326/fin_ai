"""
Agent Evaluation Service — runs the full governance audit on an agent-registered model run.
Loads agent-produced predictions from disk and plugs them into the existing governance engines.
This is a thin adapter over EvaluationService that handles agent_external model runs.
"""
import json
import logging
import numpy as np
import pandas as pd
from typing import cast, Any, List, Dict
from sqlalchemy.orm import Session

logger = logging.getLogger("finai_guard.agent_evaluation_service")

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


class AgentEvaluationService:
    """
    Runs the Responsible AI audit pipeline on predictions produced by the agent.
    The agent already did the hard work (understanding the model, running inference).
    This service just feeds those predictions into our unchanged governance engines.
    """

    def __init__(self, db: Session):
        self.db = db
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
        """
        Run governance evaluation on an agent-sourced model run.
        Loads predictions from agent artifact files on disk.
        """
        run = self.db.query(ModelRun).filter(ModelRun.id == model_run_id).first()
        if not run:
            raise ModelRunNotFound(model_run_id)

        dataset_row = self.db.query(Dataset).filter(Dataset.id == run.dataset_id).first()
        if not dataset_row:
            raise DatasetNotFound(cast(str, run.dataset_id))

        if not sensitive_attributes:
            sensitive_attributes = safe_json_loads(cast(str, run.sensitive_columns_json)) or []

        # ── Load agent artifacts ───────────────────────────────────────────────
        y_pred = np.array(self._load_json(cast(str, run.agent_y_pred_path)))
        y_test = np.array(self._load_json(cast(str, run.agent_y_test_path)))
        X_test_data = self._load_json(cast(str, run.agent_x_test_path))
        feature_names = safe_json_loads(cast(str, run.agent_feature_names_json)) or []

        y_proba = None
        if run.agent_y_proba_json:
            proba_list = safe_json_loads(cast(str, run.agent_y_proba_json))
            if proba_list:
                y_proba = np.array(proba_list)

        # Reconstruct X_test DataFrame
        if isinstance(X_test_data, list) and X_test_data and isinstance(X_test_data[0], dict):
            X_test = pd.DataFrame(X_test_data)
        elif isinstance(X_test_data, list):
            X_test = pd.DataFrame(X_test_data, columns=feature_names)
        else:
            X_test = pd.DataFrame()

        # ── Performance metrics ────────────────────────────────────────────────
        logger.info("Running Performance Evaluator...")
        perf_metrics = self.evaluator.evaluate(y_test, y_pred, y_proba)
        performance_risk = perf_metrics["performance_risk"]
        logger.info("Performance Evaluator complete.")

        # ── Fairness ──────────────────────────────────────────────────────────
        logger.info("Running Fairness Evaluator...")
        # Use the full original dataset for group membership (sensitive cols)
        df_raw = pd.read_csv(dataset_row.file_path)

        # Align df_raw to test size (last N rows, matching agent's split logic)
        n_test = len(y_test)
        df_test_orig = df_raw.tail(n_test).reset_index(drop=True)

        valid_sensitive = [a for a in sensitive_attributes if a in df_test_orig.columns]
        fairness_results = self.fairness_engine.evaluate_fairness(
            df_test_orig, y_test, y_pred, valid_sensitive
        )
        fairness_risk = self.risk_scorer.calculate_fairness_risk(fairness_results)
        logger.info("Fairness Evaluator complete.")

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
        logger.info("Running Privacy Scanner...")
        privacy_findings = self.privacy_scanner.scan_dataset(df_raw)
        _, privacy_risk = self.privacy_scanner.classify_privacy_risk(privacy_findings)
        logger.info("Privacy Scanner complete.")

        # ── Explainability ────────────────────────────────────────────────────
        # Try to load model object for SHAP if path is available
        model_obj = None
        if run.model_path and run.model_path.endswith((".pkl", ".joblib")):
            try:
                import joblib
                model_obj = joblib.load(run.model_path)
            except Exception:
                model_obj = None

        if model_obj is not None and not X_test.empty:
            logger.info("Running Explainability Engine global...")
            global_expl = self.explainability_engine.generate_global_explanation(
                model_obj, X_test, feature_names
            )
            logger.info("Running Explainability Engine summary plot...")
            shap_chart_path = self.explainability_engine.generate_shap_summary_plot(
                model_obj, X_test, feature_names, model_run_id
            )
            logger.info("Explainability Engine complete.")
            global_expl["shap_chart_url"] = f"/api/charts/shap_{model_run_id}.png"
            run.shap_chart_path = cast(Any, shap_chart_path)
        else:
            # Fallback: feature importance from feature names only
            global_expl = {
                "top_features": [{"feature": f, "importance": 1.0} for f in feature_names[:15]],
                "explanation_summary": (
                    "Model object not available for SHAP analysis. "
                    "Feature list is shown from model metadata."
                ),
            }

        expl_risk_level, expl_risk_score = self.explainability_engine.classify_explainability_risk(
            cast(List[Dict[str, Any]], global_expl["top_features"]), sensitive_attributes
        )
        global_expl["explainability_risk"] = expl_risk_level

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
        logger.info("Committing risk assessment to DB...")
        self.db.add(risk_row)

        run.shap_chart_path = cast(Any, run.shap_chart_path or "")
        run.top_features_json = cast(Any, safe_json_dumps(global_expl["top_features"]))
        self.db.add(run)
        self.db.commit()
        logger.info("Commit successful.")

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

    def _load_json(self, path: str) -> list:
        if not path:
            return []
        try:
            with open(path, "r") as f:
                return json.load(f)
        except Exception:
            return []
