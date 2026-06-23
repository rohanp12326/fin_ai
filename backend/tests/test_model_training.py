"""
Unit tests for ModelTrainer – model instantiation, training, and persistence.
"""
import os
import pytest
import numpy as np
import pandas as pd
from sklearn.datasets import make_classification
from app.ml.model_trainer import ModelTrainer
from app.core.exceptions import ModelTrainingError


@pytest.fixture
def trainer():
    return ModelTrainer()


@pytest.fixture
def binary_dataset():
    X, y = make_classification(n_samples=200, n_features=8, random_state=42)
    X_df = pd.DataFrame(X, columns=[f"f{i}" for i in range(8)])
    y_ser = pd.Series(y, name="target")
    return X_df, y_ser


class TestModelTraining:
    def test_random_forest_trains(self, trainer, binary_dataset):
        X, y = binary_dataset
        model = trainer.train_model(X, y, "random_forest")
        assert hasattr(model, "predict")

    def test_logistic_regression_trains(self, trainer, binary_dataset):
        X, y = binary_dataset
        model = trainer.train_model(X, y, "logistic_regression")
        assert hasattr(model, "predict")

    def test_decision_tree_trains(self, trainer, binary_dataset):
        X, y = binary_dataset
        model = trainer.train_model(X, y, "decision_tree")
        assert hasattr(model, "predict")

    def test_predictions_are_binary(self, trainer, binary_dataset):
        X, y = binary_dataset
        model = trainer.train_model(X, y, "random_forest")
        preds = model.predict(X)
        assert set(preds).issubset({0, 1})

    def test_unsupported_model_raises(self, trainer, binary_dataset):
        X, y = binary_dataset
        with pytest.raises(ModelTrainingError):
            trainer.train_model(X, y, "xgboost_v9999")


class TestModelPersistence:
    def test_save_and_load_model(self, trainer, binary_dataset, tmp_path):
        X, y = binary_dataset
        model = trainer.train_model(X, y, "random_forest")

        # Patch MODELS_DIR temporarily
        import app.ml.model_trainer as mt_mod
        original_dir = mt_mod.MODELS_DIR
        mt_mod.MODELS_DIR = str(tmp_path)

        try:
            path = trainer.save_model(model, "test_run_001")
            assert os.path.exists(path)

            loaded = trainer.load_model(path)
            preds_original = model.predict(X)
            preds_loaded = loaded.predict(X)
            np.testing.assert_array_equal(preds_original, preds_loaded)
        finally:
            mt_mod.MODELS_DIR = original_dir

    def test_load_missing_model_raises(self, trainer):
        with pytest.raises(FileNotFoundError):
            trainer.load_model("/tmp/nonexistent_model_xyz.pkl")
