"""
Governance Handoff Tools — 3 tools that bridge the agent's world to
the existing FinAI Guard governance audit engines.

These are the final tools the agent calls after it has collected:
  - y_pred (model predictions)
  - y_proba (probabilities, optional)
  - y_test (true labels from dataset)
  - X_test (features)
  - feature_names
"""
import json
import uuid
import numpy as np
import pandas as pd
from typing import Optional
from sqlalchemy.orm import Session
from agent.sandbox.see import SandboxExecutionEnvironment
from app.models.dataset_model import Dataset
from app.models.model_run_model import ModelRun
from app.utils.file_utils import generate_id
from app.utils.json_utils import safe_json_dumps


def register_agent_model_run(
    db: Session,
    see: SandboxExecutionEnvironment,
    dataset_path: str,
    target_column: str,
    sensitive_columns: list[str],
    y_pred: list,
    y_test: list,
    X_test_json: str,
    feature_names: list[str],
    y_proba: Optional[list] = None,
    model_object_path: Optional[str] = None,
) -> dict:
    """
    Create synthetic Dataset + ModelRun records in the DB from agent-sourced data.
    This makes the agent's output look identical to what our own ModelTrainer produces,
    so EvaluationService can process it with zero changes.

    Returns: {"model_run_id": str, "dataset_id": str}
    """
    # Validate lengths
    if len(y_pred) != len(y_test):
        return {"error": f"Length mismatch: y_pred ({len(y_pred)}) != y_test ({len(y_test)})"}

    y_pred_arr = np.array(y_pred)
    y_test_arr = np.array(y_test)

    # Validate binary/multiclass
    unique_preds = np.unique(y_pred_arr)
    if len(unique_preds) < 2:
        return {"error": f"y_pred has only one unique value ({unique_preds}). Predictions look degenerate."}

    # ── Create Dataset record ─────────────────────────────────────────────────
    try:
        df_raw = pd.read_csv(dataset_path)
    except Exception as e:
        return {"error": f"Cannot read dataset: {e}"}

    dataset_id = generate_id("ds_agent")
    dataset_row = Dataset(
        id=dataset_id,
        original_filename=dataset_path.split("/")[-1],
        stored_filename=dataset_path.split("/")[-1],
        file_path=dataset_path,
        row_count=len(df_raw),
        column_count=len(df_raw.columns),
        columns_json=safe_json_dumps(df_raw.columns.tolist()),
        missing_values_json=safe_json_dumps(df_raw.isnull().sum().to_dict()),
        sensitive_columns_json=safe_json_dumps(sensitive_columns),
        pii_columns_json=safe_json_dumps([]),
    )
    db.add(dataset_row)

    # ── Compute performance metrics ───────────────────────────────────────────
    from app.ml.performance_evaluator import PerformanceEvaluator
    y_proba_arr = np.array(y_proba) if y_proba else None
    perf = PerformanceEvaluator().evaluate(y_test_arr, y_pred_arr, y_proba_arr)

    # ── Create ModelRun record ────────────────────────────────────────────────
    model_run_id = generate_id("run_agent")

    # Serialize X_test to disk so EvaluationService can reload it
    import os
    x_test_path = os.path.join(see.workspace, f"{model_run_id}_X_test.json")
    y_test_path = os.path.join(see.workspace, f"{model_run_id}_y_test.json")
    y_pred_path = os.path.join(see.workspace, f"{model_run_id}_y_pred.json")

    with open(x_test_path, "w") as f:
        json.dump(json.loads(X_test_json) if isinstance(X_test_json, str) else X_test_json, f)
    with open(y_test_path, "w") as f:
        json.dump(y_test, f)
    with open(y_pred_path, "w") as f:
        json.dump(y_pred, f)

    from sklearn.metrics import confusion_matrix
    cm = confusion_matrix(y_test_arr, y_pred_arr).tolist()

    model_run = ModelRun(
        id=model_run_id,
        dataset_id=dataset_id,
        target_column=target_column,
        model_type="agent_external",  # Indicates this came from the agent
        model_path=model_object_path or "",
        train_rows=0,  # Agent doesn't know split details
        test_rows=len(y_test),
        accuracy=perf["accuracy"],
        precision_score=perf["precision"],
        recall=perf["recall"],
        f1_score=perf["f1_score"],
        roc_auc=perf.get("roc_auc"),
        confusion_matrix_json=safe_json_dumps(cm),
        top_features_json=safe_json_dumps([
            {"feature": f, "importance": 1.0} for f in feature_names[:10]
        ]),
        sensitive_columns_json=safe_json_dumps(sensitive_columns),
        # Store agent artifacts paths
        agent_x_test_path=x_test_path,
        agent_y_test_path=y_test_path,
        agent_y_pred_path=y_pred_path,
        agent_y_proba_json=safe_json_dumps(y_proba) if y_proba else None,
        agent_feature_names_json=safe_json_dumps(feature_names),
    )
    db.add(model_run)
    db.commit()

    return {
        "success": True,
        "model_run_id": model_run_id,
        "dataset_id": dataset_id,
        "rows_evaluated": len(y_pred),
        "unique_predictions": unique_preds.tolist(),
        "performance_preview": {
            "accuracy": perf["accuracy"],
            "f1_score": perf["f1_score"],
            "roc_auc": perf.get("roc_auc"),
        },
    }


def run_governance_audit(
    db: Session,
    model_run_id: str,
    sensitive_attributes: list[str],
) -> dict:
    """
    Trigger the full Responsible AI evaluation pipeline on an agent-registered model run.
    Calls the existing EvaluationService — zero changes to audit engines.
    Returns the full evaluation result dict including risk score and recommendations.
    """
    from app.services.agent_evaluation_service import AgentEvaluationService
    service = AgentEvaluationService(db)
    try:
        result = service.run_full_evaluation(
            model_run_id=model_run_id,
            sensitive_attributes=sensitive_attributes,
        )
        return {"success": True, "result": result}
    except Exception as e:
        return {"success": False, "error": str(e)}


def generate_report(
    db: Session,
    model_run_id: str,
) -> dict:
    """
    Generate the PDF governance report for an evaluated model run.
    Calls the existing report service pipeline.
    Returns: {report_id, download_url}
    """
    from app.services.report_service import ReportService
    service = ReportService(db)
    try:
        result = service.generate_report(model_run_id=model_run_id)
        return {"success": True, **result}
    except Exception as e:
        return {"success": False, "error": str(e)}
