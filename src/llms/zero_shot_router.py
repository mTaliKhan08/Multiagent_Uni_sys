import logging
import torch
from transformers import pipeline

logger = logging.getLogger(__name__)

class ZeroShotRouter:
    """Uses a local Zero-Shot Classifier (BART-large) for reliable offline intent routing."""
    
    def __init__(self):
        self.model_name = "facebook/bart-large-mnli"
        self.device = 0 if torch.cuda.is_available() else -1
        logger.info(f"Loading Zero-Shot Router... Model: {self.model_name}")
        
        try:
            self.classifier = pipeline("zero-shot-classification", model=self.model_name, device=self.device)
            logger.info("Zero-Shot Router successfully loaded onto GPU.")
        except Exception as e:
            logger.error(f"Failed to load Zero-Shot Router: {e}")
            raise e

    def classify(self, payload: str) -> str:
        """Classifies the payload into strict categories using offline zero-shot inference."""
        candidate_labels = ["academic appeal", "deadline extension", "visa letter", "unknown"]
        
        try:
            result = self.classifier(payload, candidate_labels)
            best_label = result['labels'][0]
            
            if best_label == "academic appeal":
                return "APPEAL"
            elif best_label == "deadline extension":
                return "EXTENSION"
            elif best_label == "visa letter":
                return "VISA"
            else:
                return "UNKNOWN"
        except Exception as e:
            logger.error(f"Zero-Shot classification failed: {e}")
            return "UNKNOWN"
