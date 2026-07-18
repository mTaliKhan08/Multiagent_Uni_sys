import logging
from collections import Counter
from src.llms.lora_router import LoraRouter
from src.llms.zero_shot_router import ZeroShotRouter
from src.llms.groq_router import GroqRouter

logger = logging.getLogger(__name__)

class ConsensusRouter:
    """Ensemble Router combining local LoRA, local Zero-Shot, and Cloud Groq via Majority Vote."""
    
    def __init__(self):
        logger.info("Initializing Ensemble Consensus Router...")
        self.lora_router = LoraRouter()
        self.zero_shot_router = ZeroShotRouter()
        self.groq_router = GroqRouter()
        logger.info("All 3 Ensemble Routers successfully loaded.")

    def _normalize_intent(self, raw_decision: str) -> str:
        """Helper to extract clean intent from noisy LLM output."""
        prediction = raw_decision.upper()
        if "APPEAL" in prediction:
            return "APPEAL"
        elif "EXTENSION" in prediction:
            return "EXTENSION"
        elif "VISA" in prediction:
            return "VISA"
        return "UNKNOWN"

    def classify(self, payload: str) -> str:
        """Runs all 3 models and takes the majority vote."""
        logger.info("[Ensemble] Fetching LoRA prediction...")
        lora_raw = self.lora_router.classify(payload)
        lora_intent = self._normalize_intent(lora_raw)
        
        logger.info("[Ensemble] Fetching Zero-Shot prediction...")
        zero_shot_intent = self.zero_shot_router.classify(payload)
        
        logger.info("[Ensemble] Fetching Groq Cloud prediction...")
        groq_raw = self.groq_router.classify(payload)
        groq_intent = self._normalize_intent(groq_raw)
        
        votes = [lora_intent, zero_shot_intent, groq_intent]
        logger.info(f"[Ensemble] Votes registered -> LoRA: {lora_intent}, ZeroShot: {zero_shot_intent}, Groq: {groq_intent}")
        
        # Majority Vote
        vote_counts = Counter(votes)
        most_common = vote_counts.most_common(2)
        
        # If there's a 3-way tie, defer to Groq (highest native intelligence)
        if len(most_common) == 3 and most_common[0][1] == 1:
            final_intent = groq_intent
        else:
            final_intent = most_common[0][0]
            
        logger.info(f"[Ensemble Consensus] Final Routing Decision: {final_intent}")
        
        # We must return a phrase that the downstream system expects, similar to original outputs
        return f"Routing decision: I will delegate this to the {final_intent} workflow."
