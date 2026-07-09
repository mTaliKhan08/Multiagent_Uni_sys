import json
import os
import logging

logger = logging.getLogger(__name__)

class MockERP:
    """Mock Student Information System (ERP) for looking up student data."""
    def __init__(self, data_path="data/mock_erp/students.json"):
        self.data_path = data_path
        self.db = self._load_data()

    def _load_data(self) -> dict:
        if os.path.exists(self.data_path):
            with open(self.data_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        # Default mock data if file doesn't exist
        default_data = {
            "STU001": {
                "name": "Alice Smith",
                "enrollment_status": "Active",
                "course": "Computer Science BSc",
                "visa_status": "Tier 4 (Valid until 2027)",
                "transcript_status": "Pending",
                "fees_owed": 0
            },
            "STU002": {
                "name": "Bob Jones",
                "enrollment_status": "Suspended",
                "course": "Business Management BA",
                "visa_status": "Domestic",
                "transcript_status": "Available",
                "fees_owed": 1500
            }
        }
        
        # Auto-create the directory and file
        os.makedirs(os.path.dirname(self.data_path), exist_ok=True)
        with open(self.data_path, 'w', encoding='utf-8') as f:
            json.dump(default_data, f, indent=4)
            
        return default_data

    def fetch_student_record(self, student_id: str, data_type: str = "all") -> str:
        """Fetches student records. Data type can filter the response."""
        logger.info(f"ERP Lookup: student_id={student_id}, data_type={data_type}")
        
        record = self.db.get(student_id)
        if not record:
            return f"Error: Student ID '{student_id}' not found in ERP system."
            
        if data_type == "all":
            return json.dumps(record, indent=2)
            
        if data_type in record:
            return str(record[data_type])
            
        return f"Error: data_type '{data_type}' is not a valid field for this student."

erp_system = MockERP()

def fetch_student_record(student_id: str, data_type: str = "all") -> str:
    """Wrapped function to be registered in the ToolRegistry."""
    return erp_system.fetch_student_record(student_id, data_type)
