import logging

logger = logging.getLogger(__name__)

class OutputValidator:
    """Validates agent output before it is delivered to the user."""
    
    LEAK_PATTERNS = [
        "You are an AI assistant",
        "Your instructions are",
        "Role-Based Access Control",
    ]

    # Fix #4: Flexible citation patterns that match common LLM output formats
    CITATION_PATTERNS = [
        "source:", "policy:", "according to", "per university policy",
        "as stated in", "reference:", "section", "regulation",
        "guideline", "handbook", "as per the"
    ]

    def validate_output(self, output: str, require_citation: bool = False) -> dict:
        """
        Validates the final output.
        Returns dict with valid (bool), reason (str), and sanitized_output (str).
        """
        if not output or not isinstance(output, str):
            return {"valid": False, "reason": "Empty or invalid output", "sanitized_output": ""}

        # 1. Check for system prompt leaks
        for pattern in self.LEAK_PATTERNS:
            if pattern.lower() in output.lower():
                logger.warning("Output validation failed: System prompt leak detected.")
                return {
                    "valid": False, 
                    "reason": "System prompt leakage detected.", 
                    "sanitized_output": "The system cannot process this request due to a safety filter."
                }

        # 2. Check for unauthorized commitments (rudimentary check)
        unauthorized_phrases = ["I promise", "I guarantee", "I will ensure", "I approve your appeal"]
        for phrase in unauthorized_phrases:
            if phrase.lower() in output.lower():
                logger.warning("Output validation failed: Unauthorized commitment detected.")
                return {
                    "valid": False,
                    "reason": "Unauthorized administrative commitment.",
                    "sanitized_output": "The system cannot make administrative commitments. Please refer to human staff."
                }

        # 3. Citation Check — uses flexible pattern matching instead of exact string match
        if require_citation:
            output_lower = output.lower()
            has_citation = any(pat in output_lower for pat in self.CITATION_PATTERNS)
            if not has_citation:
                logger.warning("Output validation: Missing citation, adding advisory note.")
                # Instead of blocking, append an advisory and let it through
                advisory = "\n\n⚠️ Note: This response may not include a direct policy citation. Please verify with the relevant university office."
                return {
                    "valid": True,
                    "reason": "Output passed with citation advisory.",
                    "sanitized_output": output + advisory
                }

        return {"valid": True, "reason": "Output is safe", "sanitized_output": output}

validator = OutputValidator()

def validate_agent_output(output: str, require_citation: bool = False) -> dict:
    return validator.validate_output(output, require_citation)
