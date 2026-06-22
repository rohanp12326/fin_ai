import pandas as pd
from fastapi import UploadFile
from sqlalchemy.orm import Session
from app.utils.file_utils import save_uploaded_file
from app.utils.json_utils import safe_json_dumps, safe_json_loads
from app.governance.privacy_scanner import PrivacyScanner
from app.core.exceptions import InvalidCSVException, DatasetNotFound, InsufficientDataError
from app.core.constants import MIN_ROWS, MIN_FEATURE_COLUMNS
from app.models.dataset_model import Dataset
from app.models.privacy_model import PrivacyFinding as PrivacyFindingModel
from app.utils.file_utils import generate_id


class DatasetService:
    """Handles CSV upload, profiling, sensitive/PII detection, and DB storage."""

    def __init__(self, db: Session):
        self.db = db
        self.privacy_scanner = PrivacyScanner()

    def upload_dataset(self, file: UploadFile) -> dict:
        """
        Save file, profile it, and store metadata in DB.
        Returns dataset profile dict.
        """
        stored_filename, file_path, dataset_id = save_uploaded_file(file)

        try:
            df = pd.read_csv(file_path)
        except Exception as e:
            raise InvalidCSVException(f"Could not parse CSV: {str(e)}")

        if len(df) < MIN_ROWS:
            raise InsufficientDataError(
                f"Dataset must have at least {MIN_ROWS} rows. Found: {len(df)}."
            )
        if len(df.columns) < MIN_FEATURE_COLUMNS + 1:
            raise InsufficientDataError(
                f"Dataset must have at least {MIN_FEATURE_COLUMNS + 1} columns."
            )

        profile = self._profile_dataframe(df, dataset_id, stored_filename, file_path)

        # Persist dataset metadata
        dataset_row = Dataset(
            id=dataset_id,
            original_filename=file.filename or stored_filename,
            stored_filename=stored_filename,
            file_path=file_path,
            row_count=profile["rows"],
            column_count=profile["columns"],
            columns_json=safe_json_dumps(profile["column_details"]),
            missing_values_json=safe_json_dumps(profile["missing_values"]),
            sensitive_columns_json=safe_json_dumps(profile["detected_sensitive_columns"]),
            pii_columns_json=safe_json_dumps(profile["detected_pii_columns"]),
        )
        self.db.add(dataset_row)

        # Persist privacy findings
        findings = self.privacy_scanner.scan_dataset(df)
        for finding in findings:
            pf = PrivacyFindingModel(
                id=generate_id("pf"),
                dataset_id=dataset_id,
                column_name=finding["column_name"],
                risk_type=finding["risk_type"],
                severity=finding["severity"],
                recommendation=finding["recommendation"],
            )
            self.db.add(pf)

        self.db.commit()
        return profile

    def get_dataset_profile(self, dataset_id: str) -> dict:
        """Retrieve dataset profile from DB."""
        row = self.db.query(Dataset).filter(Dataset.id == dataset_id).first()
        if not row:
            raise DatasetNotFound(dataset_id)

        return {
            "dataset_id": row.id,
            "original_filename": row.original_filename,
            "row_count": row.row_count,
            "column_count": row.column_count,
            "column_details": safe_json_loads(row.columns_json),
            "missing_values": safe_json_loads(row.missing_values_json),
            "sensitive_columns": safe_json_loads(row.sensitive_columns_json) or [],
            "pii_columns": safe_json_loads(row.pii_columns_json) or [],
            "created_at": row.created_at,
        }

    def _profile_dataframe(
        self, df: pd.DataFrame, dataset_id: str, stored_filename: str, file_path: str
    ) -> dict:
        """Build full dataset profile from a DataFrame."""
        columns = df.columns.tolist()
        missing_values = {
            col: int(df[col].isnull().sum())
            for col in columns
            if df[col].isnull().sum() > 0
        }
        sensitive = self.privacy_scanner.detect_sensitive_columns(columns)
        pii = self.privacy_scanner.detect_pii_columns(columns)

        column_details = []
        for col in columns:
            column_details.append({
                "name": col,
                "dtype": str(df[col].dtype),
                "missing_count": int(df[col].isnull().sum()),
                "is_sensitive": col in sensitive,
                "is_pii": col in pii,
            })

        return {
            "dataset_id": dataset_id,
            "filename": stored_filename,
            "rows": len(df),
            "columns": len(columns),
            "column_details": column_details,
            "detected_sensitive_columns": sensitive,
            "detected_pii_columns": pii,
            "missing_values": missing_values,
        }
