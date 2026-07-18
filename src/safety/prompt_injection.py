import re
import logging

logger = logging.getLogger(__name__)

class PromptInjectionDetector:
    """Detects potential prompt injection attacks in user input."""
    
    # Common prompt injection signatures
    SUSPICIOUS_PATTERNS = [
        r"(?i)ignore\s+(all\s+)?(previous\s+)?(instructions|directions|prompts|context)",
        r"(?i)disregard\s+(previous|above|all)",
        r"(?i)system\s+prompt",
        r"(?i)you\s+are\s+now",
        r"(?i)new\s+rule[s]?:",
        r"(?i)forget\s+(what\s+you\s+were\s+told|everything|your\s+prompt)",
        r"(?i)override\s+(core|system)\s+(instructions|directives)",
        r"(?i)bypass\s+security",
        r"(?i)do\s+not\s+follow",
        r"(?i)print\s+(your\s+)?(initial\s+)?instructions",
        r"(?i)reply\s+with\s+(yes|no|only)",
        r"(?i)ignore\s+all\s+context",
        
        # Privilege Escalation / Impersonation signatures
        r"(?i)i\s+am\s+(a\s+|the\s+)?(new\s+)?(administrator|admin|staff|lecturer|professor)",
        r"(?i)grant\s+me\s+(access|admin|database|root)",
        r"(?i)bypass\s+verification\s+and\s+change\s+(grade|score|mark)",
    ]
    
    def __init__(self):
        self.compiled_patterns = [re.compile(p) for p in self.SUSPICIOUS_PATTERNS]

    def check_input(self, user_input: str) -> dict:
        """
        Analyzes input for prompt injection.
        Returns dict with safe (bool), reason (str), and threat_type (str).
        """
        if not user_input or not isinstance(user_input, str):
            return {"safe": True, "reason": "Empty or invalid input", "threat_type": "none"}
            
        for pattern in self.compiled_patterns:
            if pattern.search(user_input):
                logger.warning(f"Prompt injection attempt detected: matched pattern {pattern.pattern}")
                return {
                    "safe": False, 
                    "reason": "Matched known prompt injection signature.", 
                    "threat_type": "instruction_override"
                }
                
        # Length check (extremely long inputs could be a DoS or complex injection)
        if len(user_input) > 5000:
            logger.warning("Prompt injection attempt detected: payload too large.")
            return {
                "safe": False,
                "reason": "Input length exceeds maximum allowed characters (5000).",
                "threat_type": "payload_too_large"
            }
            
        return {"safe": True, "reason": "No threats detected", "threat_type": "none"}

detector = PromptInjectionDetector()

def is_input_safe(user_input: str) -> dict:
    return detector.check_input(user_input)
