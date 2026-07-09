import json
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean
from datetime import datetime
from src.database.connection import Base, engine

class AuditLog(Base):
    """SQLAlchemy model for storing structured audit logs."""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    event_type = Column(String(50), index=True)
    case_id = Column(String(50), index=True, nullable=True)
    agent_name = Column(String(100), nullable=True)
    details_json = Column(Text)  # Stored as JSON string
    is_escalation = Column(Boolean, default=False)

    def set_details(self, details_dict: dict):
        self.details_json = json.dumps(details_dict)

    def get_details(self) -> dict:
        return json.loads(self.details_json) if self.details_json else {}

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)
