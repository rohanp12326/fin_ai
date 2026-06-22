import os
import joblib
from app.core.config import MODELS_DIR


class ModelRegistry:
    """Loads persisted models by model_run_id."""

    def load(self, model_run_id: str):
        """Load model from storage by run ID."""
        path = os.path.join(MODELS_DIR, f"{model_run_id}.pkl")
        if not os.path.exists(path):
            raise FileNotFoundError(f"Model not found: {path}")
        return joblib.load(path)
