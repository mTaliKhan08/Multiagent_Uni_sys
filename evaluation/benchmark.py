import pandas as pd
import matplotlib.pyplot as plt
import os

class FinalBenchmark:
    """Compares metrics between the Baseline Engine, the Phase 1 MAS, and Phase 2 MAS."""
    
    def __init__(self, stress_test_results="evaluation/reports/stress_test_results.csv"):
        self.results_file = stress_test_results

    def generate_report(self):
        if not os.path.exists(self.results_file):
            print(f"Error: {self.results_file} not found. Run stress_tester.py first.")
            return
            
        df = pd.read_csv(self.results_file)
        
        # Calculate overall accuracy and latency
        summary = df.groupby("engine").agg(
            Accuracy=("success", "mean"),
            Avg_Latency=("latency", "mean"),
            Escalation_Rate=("escalated", "mean")
        ).reset_index()
        
        # Convert proportions to percentages
        summary["Accuracy"] *= 100
        summary["Escalation_Rate"] *= 100
        
        print("\n--- Final Pre vs Post Benchmark Report ---")
        print(summary.to_string(index=False))
        
        # Visualization (Saves a PNG)
        try:
            fig, ax = plt.subplots(1, 3, figsize=(15, 5))
            
            # Accuracy Plot
            ax[0].bar(summary["engine"], summary["Accuracy"], color=['blue', 'green', 'orange'])
            ax[0].set_title("System Accuracy (%)")
            ax[0].set_ylim(0, 100)
            
            # Latency Plot
            ax[1].bar(summary["engine"], summary["Avg_Latency"], color=['blue', 'green', 'orange'])
            ax[1].set_title("Average Latency (s)")
            
            # Escalation Plot
            ax[2].bar(summary["engine"], summary["Escalation_Rate"], color=['blue', 'green', 'orange'])
            ax[2].set_title("Escalation Rate (%)")
            ax[2].set_ylim(0, 100)
            
            plt.tight_layout()
            os.makedirs("evaluation/reports/figures", exist_ok=True)
            plt.savefig("evaluation/reports/figures/benchmark_summary.png")
            print("\nBenchmark visualization saved to evaluation/reports/figures/benchmark_summary.png")
            
        except Exception as e:
            print(f"Failed to generate visualization (possibly missing matplotlib): {e}")

if __name__ == "__main__":
    benchmark = FinalBenchmark()
    benchmark.generate_report()
