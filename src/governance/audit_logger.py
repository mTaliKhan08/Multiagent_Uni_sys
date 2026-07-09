import json
import os
import logging
from datetime import datetime
from src.database.connection import SessionLocal
from src.database.models import AuditLog

logger = logging.getLogger(__name__)

class AuditLogger:
    """Maintains a secure audit trail of all MAS decisions and actions (Dual JSON/SQLite)."""
    
    def __init__(self, log_dir: str = "data/logs"):
        self.log_dir = log_dir
        self.json_log_file = os.path.join(log_dir, "audit_trail.jsonl")
        os.makedirs(self.log_dir, exist_ok=True)
        
    def log_event(self, event_type: str, details: dict, case_id: str = None, is_escalation: bool = False, agent_name: str = None):
        """Logs an event to both JSONL and SQLite."""
        event_dict = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            "case_id": case_id,
            "agent_name": agent_name,
            "details": details,
            "is_escalation": is_escalation
        }
        
        # 1. JSONL Log
        try:
            with open(self.json_log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(event_dict) + "\n")
        except Exception as e:
            logger.error(f"Failed to write JSON audit log: {e}")

        # 2. SQLite Log
        try:
            with SessionLocal() as db:
                db_log = AuditLog(
                    event_type=event_type,
                    case_id=case_id,
                    agent_name=agent_name,
                    is_escalation=is_escalation
                )
                db_log.set_details(details)
                db.add(db_log)
                db.commit()
        except Exception as e:
            logger.error(f"Failed to write SQLite audit log: {e}")

    def log_escalation(self, case_id: str, agent_name: str, reason: str, context: dict):
        """Specifically logs human escalation events."""
        self.log_event("ESCALATION", {
            "reason": reason,
            "context": context
        }, case_id=case_id, is_escalation=True, agent_name=agent_name)
        logger.warning(f"Case {case_id} escalated by {agent_name}. Reason: {reason}")
        
    def log_tool_access(self, agent_name: str, tool_name: str, success: bool, reason: str = "", case_id: str = None):
        """Logs tool permission events (allow/deny)."""
        self.log_event("TOOL_ACCESS", {
            "tool": tool_name,
            "success": success,
            "reason": reason
        }, case_id=case_id, agent_name=agent_name)

audit_logger = AuditLogger()
