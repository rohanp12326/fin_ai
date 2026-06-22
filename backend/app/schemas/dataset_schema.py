from pydantic import BaseModel
from typing import Optional, Dict, List
from datetime import datetime


class ColumnInfo(BaseModel):
    name: str
    dtype: str
    missing_count: int
    is_sensitive: bool
    is_pii: bool


class DatasetUploadResponse(BaseModel):
    dataset_id: str
    filename: str
    rows: int
    columns: int
    detected_sensitive_columns: List[str]
    detected_pii_columns: List[str]
    missing_values: Dict[str, int]
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DatasetProfile(BaseModel):
    dataset_id: str
    original_filename: str
    row_count: int
    column_count: int
    columns: List[ColumnInfo]
    sensitive_columns: List[str]
    pii_columns: List[str]
    missing_values: Dict[str, int]
    created_at: Optional[datetime] = None
