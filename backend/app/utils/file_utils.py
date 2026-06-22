import os
import uuid
import shutil
from fastapi import UploadFile
from app.core.config import DATASETS_DIR, MAX_FILE_SIZE_MB
from app.core.exceptions import InvalidCSVException, FileTooLargeException


def generate_id(prefix: str = "") -> str:
    """Generate a unique ID with optional prefix."""
    uid = str(uuid.uuid4()).replace("-", "")[:12]
    return f"{prefix}_{uid}" if prefix else uid


def save_uploaded_file(file: UploadFile) -> tuple[str, str, str]:
    """
    Save an uploaded file to the datasets directory.
    Returns (stored_filename, file_path, dataset_id).
    """
    if not file.filename or not file.filename.endswith(".csv"):
        raise InvalidCSVException("Only .csv files are supported.")

    dataset_id = generate_id("ds")
    stored_filename = f"{dataset_id}.csv"
    file_path = os.path.join(DATASETS_DIR, stored_filename)

    # Check file size
    content = file.file.read()
    size_mb = len(content) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise FileTooLargeException(MAX_FILE_SIZE_MB)

    with open(file_path, "wb") as f:
        f.write(content)

    return stored_filename, file_path, dataset_id


def delete_file(file_path: str) -> bool:
    """Delete a file if it exists."""
    if os.path.exists(file_path):
        os.remove(file_path)
        return True
    return False


def get_report_path(report_id: str) -> str:
    from app.core.config import REPORTS_DIR
    return os.path.join(REPORTS_DIR, f"{report_id}.pdf")


def get_model_path(model_run_id: str) -> str:
    from app.core.config import MODELS_DIR
    return os.path.join(MODELS_DIR, f"{model_run_id}.pkl")


def get_chart_path(name: str) -> str:
    from app.core.config import CHARTS_DIR
    return os.path.join(CHARTS_DIR, f"{name}.png")
