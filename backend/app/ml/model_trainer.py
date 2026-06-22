import joblib
import os
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from app.core.config import RANDOM_SEED, MODELS_DIR
from app.core.exceptions import ModelTrainingError


SUPPORTED_MODELS = {
    "logistic_regression": lambda: LogisticRegression(
        max_iter=1000, random_state=RANDOM_SEED, class_weight="balanced"
    ),
    "random_forest": lambda: RandomForestClassifier(
        n_estimators=100, random_state=RANDOM_SEED, class_weight="balanced", n_jobs=-1
    ),
    "decision_tree": lambda: DecisionTreeClassifier(
        max_depth=8, random_state=RANDOM_SEED, class_weight="balanced"
    ),
}


class ModelTrainer:
    """Handles ML model instantiation, training, and persistence."""

    def get_model(self, model_type: str):
        """Return a fresh, untrained sklearn model instance."""
        if model_type not in SUPPORTED_MODELS:
            raise ModelTrainingError(f"Unsupported model type: {model_type}")
        return SUPPORTED_MODELS[model_type]()

    def train_model(self, X_train, y_train, model_type: str):
        """Train the selected model and return the fitted instance."""
        try:
            model = self.get_model(model_type)
            model.fit(X_train, y_train)
            return model
        except Exception as e:
            raise ModelTrainingError(str(e))

    def save_model(self, model, model_run_id: str) -> str:
        """Persist fitted model to disk using joblib. Returns file path."""
        os.makedirs(MODELS_DIR, exist_ok=True)
        path = os.path.join(MODELS_DIR, f"{model_run_id}.pkl")
        joblib.dump(model, path)
        return path

    def load_model(self, model_path: str):
        """Load a model from disk."""
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")
        return joblib.load(model_path)
