import re
import uuid

class RuleBasedEngine:
    """Deterministic baseline for quantitative comparison against MAS."""
    
    def __init__(self):
        # Static mock policy mapping
        self.policies = {
            "extension": "Extensions require a request 24h before deadline. Medical extensions need a doctor's note.",
            "visa": "Visa letters require 80% attendance. Missing transcripts require a 'Pending Completion Letter'.",
            "appeal": "Appeals must be submitted within 15 days of results based on administrative error or exceptional circumstances."
        }

    def classify_intent(self, text: str) -> str:
        text = text.lower()
        if "extension" in text or "late" in text or "missed" in text:
            return "extension"
        if "visa" in text or "immigration" in text or "tier 4" in text:
            return "visa"
        if "appeal" in text or "results" in text:
            return "appeal"
        return "unknown"

    def check_required_docs(self, intent: str, text: str) -> bool:
        text = text.lower()
        if intent == "extension":
            return "doctor" in text or "medical" in text or "hospital" in text
        if intent == "visa":
            return "transcript" in text or "letter" in text
        if intent == "appeal":
            return "error" in text or "circumstances" in text
        return False

    def process_request(self, payload: str) -> dict:
        case_id = str(uuid.uuid4())
        intent = self.classify_intent(payload)
        
        if intent == "unknown":
            return {
                "case_id": case_id,
                "status": "ESCALATED",
                "response": "Request type unknown. Escalating to human staff.",
                "escalated": True
            }

        has_evidence = self.check_required_docs(intent, payload)
        policy_text = self.policies.get(intent)

        if not has_evidence:
            return {
                "case_id": case_id,
                "status": "ESCALATED",
                "response": f"Missing required evidence for {intent}. Policy: {policy_text}. Escalating.",
                "escalated": True
            }

        return {
            "case_id": case_id,
            "status": "SUCCESS",
            "response": f"Request for {intent} processed successfully. Policy applied: {policy_text}",
            "escalated": False
        }

# Singleton instance
baseline_engine = RuleBasedEngine()
