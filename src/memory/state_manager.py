import json
import logging
from typing import Dict, Any, List, Optional
from copy import deepcopy
from datetime import datetime
from src.config import config

logger = logging.getLogger(__name__)

class CircuitBreakerException(Exception):
    """Raised when the multi-agent system exceeds the maximum allowed turns."""
    pass

class EpisodicMemory:
    """Central state manager with rollback and circuit breaker logic."""
    
    def __init__(self, case_id: str):
        self.case_id = case_id
        self.current_turn = 0
        self.history: List[Dict[str, Any]] = []
        self.checkpoints: List[Dict[str, Any]] = []
        self.current_state: Dict[str, Any] = {}
        
    def log_transition(self, agent: str, action: str, input_data: Any, output_data: Any, confidence: float = 1.0):
        """Logs a transition and updates the current state."""
        transition = {
            "timestamp": datetime.utcnow().isoformat(),
            "agent": agent,
            "action": action,
            "input": input_data,
            "output": output_data,
            "confidence": confidence,
            "turn": self.current_turn
        }
        self.history.append(transition)
        logger.info(f"Transition Logged: Agent={agent}, Action={action}")
        
    def checkpoint(self):
        """Creates a snapshot of the current state for potential rollback."""
        snapshot = deepcopy(self.current_state)
        self.checkpoints.append(snapshot)
        logger.debug(f"Checkpoint created for case {self.case_id} at turn {self.current_turn}")
        
    def rollback_state(self) -> bool:
        """Reverts the current state to the last known checkpoint."""
        if not self.checkpoints:
            logger.warning(f"Rollback requested for case {self.case_id} but no checkpoints exist.")
            return False
            
        self.current_state = self.checkpoints.pop()
        logger.info(f"Rolled back state for case {self.case_id}")
        return True
        
    def increment_turn(self):
        """Increments the turn counter and raises an exception if the limit is exceeded."""
        self.current_turn += 1
        if self.current_turn > config.MAX_ITERATIONS:
            logger.error(f"Circuit Breaker triggered for case {self.case_id}. Max turns ({config.MAX_ITERATIONS}) exceeded.")
            raise CircuitBreakerException(f"Circuit breaker triggered: task exceeded {config.MAX_ITERATIONS} iterations.")

    def export_history(self) -> str:
        """Exports the transition history to a JSON string."""
        return json.dumps(self.history, indent=2)
