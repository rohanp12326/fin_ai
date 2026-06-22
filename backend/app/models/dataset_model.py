from sqlalchemy import Column, String, Integer, Text, DateTime
from sqlalchemy.sql import func
from app.db.database import Base


class Dataset(Base):
    __tablename__ = "datasets"

    id = Column(String, primary_key=True, index=True)
    original_filename = Column(String, nullable=False)
    stored_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    row_count = Column(Integer)
    column_count = Column(Integer)
    columns_json = Column(Text)           # JSON list of column info
    missing_values_json = Column(Text)    # JSON {col: count}
    sensitive_columns_json = Column(Text) # JSON list
    pii_columns_json = Column(Text)       # JSON list
    created_at = Column(DateTime(timezone=True), server_default=func.now())
