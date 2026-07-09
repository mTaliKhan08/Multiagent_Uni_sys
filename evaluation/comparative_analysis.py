import pandas as pd
import json
import os
from evaluation.metrics import PerformanceMetrics
from src.main import AcademicAdminSystem
from src.baseline.rule_engine import baseline_engine

class ComparativeEvaluator:
    """Evaluates MAS against Baseline as defined in the position paper."""
    
    def __init__(self, dataset_path="data/test_cases/test_dataset.csv"):
        self.dataset_path = dataset_path
        self.mas = AcademicAdminSystem()
        self.metrics = PerformanceMetrics()

    def run_evaluation(self, limit: int = 10):
        """Runs the simulation on a subset or all cases."""
        if not os.path.exists(self.dataset_path):
            print(f"Dataset not found at {self.dataset_path}")
            return
            
        df = pd.read_csv(self.dataset_path).head(limit)
        
        results = []
        for index, row in df.iterrows():
            payload = row["payload"]
            
            # 1. Baseline Run
            baseline_result, b_latency = self.metrics.measure_latency(baseline_engine.process_request, payload)
            
            # 2. MAS Run
            mas_result, m_latency = self.metrics.measure_latency(self.mas.process_request, payload)
            
            results.append({
                "case_id": row["case_id"],
                "expected": row["expected_outcome"],
                "baseline_status": baseline_result["status"],
                "baseline_escalated": baseline_result["escalated"],
                "baseline_latency": b_latency,
                "mas_status": mas_result["status"],
                "mas_escalated": mas_result["escalated"],
                "mas_latency": m_latency,
            })
            
        results_df = pd.DataFrame(results)
        
        # Calculate Aggregates
        total = len(results_df)
        b_escalations = results_df["baseline_escalated"].sum()
        m_escalations = results_df["mas_escalated"].sum()
        
        print("\n--- Evaluation Summary ---")
        print(f"Total Cases Run: {total}")
        print(f"Baseline Escalation Rate: {self.metrics.calculate_escalation_rate(total, b_escalations)}%")
        print(f"MAS Escalation Rate: {self.metrics.calculate_escalation_rate(total, m_escalations)}%")
        print(f"Avg Baseline Latency: {results_df['baseline_latency'].mean():.2f}s")
        print(f"Avg MAS Latency: {results_df['mas_latency'].mean():.2f}s")
        
        # Save results
        os.makedirs("evaluation/reports", exist_ok=True)
        results_df.to_csv("evaluation/reports/comparative_results.csv", index=False)
        print("Detailed results saved to evaluation/reports/comparative_results.csv")

if __name__ == "__main__":
    evaluator = ComparativeEvaluator()
    evaluator.run_evaluation(limit=5)
