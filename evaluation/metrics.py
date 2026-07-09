import time
from typing import Callable, Dict, Any

class PerformanceMetrics:
    """Calculates latency, token cost, F1, and escalation rates."""
    
    @staticmethod
    def measure_latency(func: Callable, *args, **kwargs) -> tuple[Any, float]:
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        return result, round(end - start, 2)
    
    @staticmethod
    def calculate_f1(true_positives: int, false_positives: int, false_negatives: int) -> float:
        try:
            precision = true_positives / (true_positives + false_positives)
            recall = true_positives / (true_positives + false_negatives)
            return 2 * (precision * recall) / (precision + recall)
        except ZeroDivisionError:
            return 0.0

    @staticmethod
    def calculate_escalation_rate(total_cases: int, escalated_cases: int) -> float:
        if total_cases == 0: return 0.0
        return round((escalated_cases / total_cases) * 100, 2)
