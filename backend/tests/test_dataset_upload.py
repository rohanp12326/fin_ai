"""
Unit tests for DatasetService – CSV upload, validation, and profiling.
"""
import pytest
import io
import pandas as pd
from unittest.mock import MagicMock, patch
from fastapi import UploadFile
from app.services.dataset_service import DatasetService
from app.core.exceptions import InvalidCSVException, InsufficientDataError


def _make_db():
    """Return a mock SQLAlchemy Session."""
    return MagicMock()


def _make_upload_file(content: str, filename: str = "test.csv") -> UploadFile:
    """Create a FastAPI UploadFile-like mock from a string."""
    mock_file = MagicMock(spec=UploadFile)
    mock_file.filename = filename
    mock_file.file = io.BytesIO(content.encode())
    return mock_file


class TestDatasetServiceUpload:
    """Tests for DatasetService.upload_dataset."""

    @patch("app.services.dataset_service.save_uploaded_file")
    def test_valid_csv_upload(self, mock_save, tmp_path):
        """Valid CSV with enough rows and columns should return profile dict."""
        csv_content = "age,income,gender,default_status\n"
        csv_content += "".join(f"{25+i},{30000+i},M,{i%2}\n" for i in range(120))
        csv_path = tmp_path / "sample.csv"
        csv_path.write_text(csv_content)

        mock_save.return_value = ("sample.csv", str(csv_path), "ds_test001")

        db = _make_db()
        svc = DatasetService(db)
        upload = _make_upload_file(csv_content)
        profile = svc.upload_dataset(upload)

        assert profile["rows"] >= 100
        assert profile["dataset_id"] == "ds_test001"
        assert "age" in profile["detected_sensitive_columns"]
        assert "gender" in profile["detected_sensitive_columns"]

    @patch("app.services.dataset_service.save_uploaded_file")
    def test_insufficient_rows_raises(self, mock_save, tmp_path):
        """Dataset with fewer than MIN_ROWS should raise InsufficientDataError."""
        csv_content = "age,income,default_status\n"
        csv_content += "".join(f"{i},{i*100},{i%2}\n" for i in range(50))
        csv_path = tmp_path / "small.csv"
        csv_path.write_text(csv_content)
        mock_save.return_value = ("small.csv", str(csv_path), "ds_small")

        db = _make_db()
        svc = DatasetService(db)
        upload = _make_upload_file(csv_content)

        with pytest.raises(InsufficientDataError):
            svc.upload_dataset(upload)

    def test_sensitive_column_detection(self):
        """Sensitive column detector should catch age, gender, caste etc."""
        db = _make_db()
        svc = DatasetService(db)
        columns = ["age", "income", "gender", "loan_amount", "pincode", "default_status"]
        sensitive = svc.privacy_scanner.detect_sensitive_columns(columns)
        assert "age" in sensitive
        assert "gender" in sensitive
        assert "pincode" in sensitive
        assert "income" not in sensitive

    def test_pii_column_detection(self):
        """PII detector should catch email, phone, aadhaar, pan etc."""
        db = _make_db()
        svc = DatasetService(db)
        columns = ["name", "email", "phone", "income", "age", "aadhaar_id"]
        pii = svc.privacy_scanner.detect_pii_columns(columns)
        assert "email" in pii
        assert "phone" in pii
        assert "name" in pii
        assert "income" not in pii
