from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.db.database import Base


class PrivacyFinding(Base):
    __tablename__ = "privacy_findings"

    id = Column(String, primary_key=True, index=True)
    dataset_id = Column(String, ForeignKey("datasets.id"), nullable=False)
    column_name = Column(String, nullable=False)
    risk_type = Column(String)      # Direct PII / Sensitive Attribute / Proxy / Financial
    severity = Column(String)       # High / Medium / Low
    recommendation = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
