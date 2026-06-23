from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import DATABASE_URL

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # needed for SQLite
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def create_tables():
    """Create all database tables."""
    # Import all models to register them with metadata
    from app.models.dataset_model import Dataset
    from app.models.fairness_model import FairnessResult
    from app.models.model_run_model import ModelRun
    from app.models.privacy_model import PrivacyFinding
    from app.models.report_model import GovernanceReport
    from app.models.risk_model import RiskAssessment
    
    Base.metadata.create_all(bind=engine)
