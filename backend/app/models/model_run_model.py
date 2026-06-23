from sqlalchemy import Column, String, Integer, Float, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.db.database import Base


class ModelRun(Base):
    __tablename__ = "model_runs"

    id = Column(String, primary_key=True, index=True)
    dataset_id = Column(String, ForeignKey("datasets.id"), nullable=False)
    target_column = Column(String, nullable=False)
    model_type = Column(String, nullable=False)
    model_path = Column(String)
    sensitive_columns_json = Column(Text)   # JSON list of selected sensitive attrs
    train_rows = Column(Integer)
    test_rows = Column(Integer)
    accuracy = Column(Float)
    precision_score = Column(Float)
    recall = Column(Float)
    f1_score = Column(Float)
    roc_auc = Column(Float)
    confusion_matrix_json = Column(Text)    # JSON
    top_features_json = Column(Text)        # JSON list of {feature, importance}
    shap_chart_path = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # ── Agent Audit fields (populated when model_type == "agent_external") ────
    agent_x_test_path = Column(String)          # Path to X_test JSON in workspace
    agent_y_test_path = Column(String)          # Path to y_test JSON in workspace
    agent_y_pred_path = Column(String)          # Path to y_pred JSON in workspace
    agent_y_proba_json = Column(Text)           # JSON list of probabilities (optional)
    agent_feature_names_json = Column(Text)     # JSON list of feature names
