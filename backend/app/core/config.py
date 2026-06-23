import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent.parent

DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./finai_guard.db")
STORAGE_BASE: str = os.getenv("STORAGE_BASE", str(BASE_DIR / "storage"))
MAX_FILE_SIZE_MB: int = int(os.getenv("MAX_FILE_SIZE_MB", "20"))
RANDOM_SEED: int = int(os.getenv("RANDOM_SEED", "42"))
ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

DATASETS_DIR = os.path.join(STORAGE_BASE, "datasets")
MODELS_DIR = os.path.join(STORAGE_BASE, "models")
CHARTS_DIR = os.path.join(STORAGE_BASE, "charts")
REPORTS_DIR = os.path.join(STORAGE_BASE, "reports")
LOGS_DIR = os.path.join(STORAGE_BASE, "logs")

# Ensure storage directories exist
for _dir in [DATASETS_DIR, MODELS_DIR, CHARTS_DIR, REPORTS_DIR, LOGS_DIR]:
    os.makedirs(_dir, exist_ok=True)
