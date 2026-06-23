from sqlalchemy.orm import Session
from app.ml.preprocessing import PreprocessingEngine
from app.ml.model_trainer import ModelTrainer
from app.ml.performance_evaluator import PerformanceEvaluator
from app.models.dataset_model import Dataset
from app.models.model_run_model import ModelRun
from app.utils.file_utils import generate_id
from app.utils.json_utils import safe_json_dumps, safe_json_loads
from app.utils.chart_utils import save_confusion_matrix_chart, save_feature_importance_chart
from app.core.exceptions import DatasetNotFound, InsufficientDataError
from app.core.config import CHARTS_DIR
import os


class ModelService:
    """Orchestrates the full model training pipeline."""

    def __init__(self, db: Session):
        self.db = db
        self.preprocessor = PreprocessingEngine()
        self.trainer = ModelTrainer()
        self.evaluator = PerformanceEvaluator()

    def train_model(
        self,
        dataset_id: str,
        target_column: str,
        model_type: str,
        sensitive_columns: list[str],
        test_size: float,
    ) -> dict:
        """
        Full training pipeline:
        1. Load and preprocess dataset
        2. Train selected model
        3. Evaluate performance
        4. Save model + artifacts
        5. Persist to DB
        """
        # Fetch dataset record
        dataset_row = self.db.query(Dataset).filter(Dataset.id == dataset_id).first()
        if not dataset_row:
            raise DatasetNotFound(dataset_id)

        # Preprocess
        data = self.preprocessor.preprocess(
            file_path=dataset_row.file_path,
            target_column=target_column,
            sensitive_columns=sensitive_columns,
            test_size=test_size,
        )

        # Validate binary classification
        unique_classes = data["y_train"].nunique()
        if unique_classes != 2:
            raise InsufficientDataError(
                f"Target column must be binary (have exactly 2 classes). Found {unique_classes} classes."
            )

        # Train
        model = self.trainer.train_model(data["X_train"], data["y_train"], model_type)

        # Predict
        y_pred = model.predict(data["X_test"])
        y_proba = None
        if hasattr(model, "predict_proba"):
            try:
                proba = model.predict_proba(data["X_test"])
                if proba.shape[1] >= 2:
                    y_proba = proba[:, 1]
            except Exception:
                pass

        # Evaluate
        metrics = self.evaluator.evaluate(data["y_test"], y_pred, y_proba)

        # Get feature importances
        top_features = self._get_feature_importances(model, data["feature_names"])

        # Generate and save model ID
        model_run_id = generate_id("run")
        model_path = self.trainer.save_model(model, model_run_id)

        # Save confusion matrix chart
        cm_path = os.path.join(CHARTS_DIR, f"cm_{model_run_id}.png")
        try:
            save_confusion_matrix_chart(
                metrics["confusion_matrix"], ["0", "1"], cm_path
            )
        except Exception:
            cm_path = ""

        # Save feature importance chart
        fi_path = os.path.join(CHARTS_DIR, f"fi_{model_run_id}.png")
        try:
            save_feature_importance_chart(top_features, fi_path)
        except Exception:
            fi_path = ""

        # Persist model run
        model_run = ModelRun(
            id=model_run_id,
            dataset_id=dataset_id,
            target_column=target_column,
            model_type=model_type,
            model_path=model_path,
            sensitive_columns_json=safe_json_dumps(sensitive_columns),
            train_rows=len(data["X_train"]),
            test_rows=len(data["X_test"]),
            accuracy=metrics["accuracy"],
            precision_score=metrics["precision"],
            recall=metrics["recall"],
            f1_score=metrics["f1_score"],
            roc_auc=metrics["roc_auc"],
            confusion_matrix_json=safe_json_dumps(metrics["confusion_matrix"]),
            top_features_json=safe_json_dumps(top_features),
        )
        self.db.add(model_run)
        self.db.commit()

        return {
            "model_run_id": model_run_id,
            "model_type": model_type,
            "status": "trained",
            "metrics": {
                "accuracy": metrics["accuracy"],
                "precision": metrics["precision"],
                "recall": metrics["recall"],
                "f1_score": metrics["f1_score"],
                "roc_auc": metrics["roc_auc"],
                "confusion_matrix": metrics["confusion_matrix"],
            },
            "train_rows": len(data["X_train"]),
            "test_rows": len(data["X_test"]),
            "top_features": top_features[:5],
            "cm_chart_url": f"/api/charts/cm_{model_run_id}.png" if cm_path else None,
        }

    def _get_feature_importances(self, model, feature_names: list[str]) -> list[dict]:
        """Extract feature importances from the trained model."""
        import numpy as np
        if hasattr(model, "feature_importances_"):
            importances = model.feature_importances_
        elif hasattr(model, "coef_"):
            importances = abs(model.coef_[0])
        else:
            importances = [1.0] * len(feature_names)

        indices = sorted(range(len(importances)), key=lambda i: importances[i], reverse=True)
        return [
            {"feature": feature_names[i], "importance": round(float(importances[i]), 4)}
            for i in indices
        ]
