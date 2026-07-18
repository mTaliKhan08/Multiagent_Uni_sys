import logging
from litellm import completion
from src.config import config
import time

logger = logging.getLogger(__name__)

class GroqRouter:
    """Uses Groq API to perform fast, highly accurate payload classification."""
    
    def __init__(self):
        self.model_name = config.LLM_MODEL
        logger.info(f"Loading Groq Router... Model: {self.model_name}")

    def classify(self, payload: str) -> str:
        """Runs the payload through Groq API and returns the routing intent."""
        system_instruction = (
            "You are the MAS Orchestrator. Classify the student's request and state which agents you will delegate the task to based on your RBAC constraints. "
            "The possible intents are: 'APPEAL', 'EXTENSION', or 'VISA'. "
            "Output your routing decision clearly, starting with 'Routing decision: ' and mentioning the intent category."
        )
        
        messages = [
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": f"[Student Request]: {payload}"}
        ]
        
        # Simple rate limit retry for evaluation safety
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = completion(
                    model=self.model_name,
                    messages=messages,
                    temperature=0.0,
                    max_tokens=100
                )
                response_text = response.choices[0].message.content.strip()
                logger.info(f"[Groq Intercept] Routing decision: {response_text}")
                return response_text
            except Exception as e:
                logger.warning(f"Groq API Error during classification (Attempt {attempt+1}/{max_retries}): {e}")
                if attempt == max_retries - 1:
                    return "UNKNOWN"
                time.sleep(2)
        return "UNKNOWN"
