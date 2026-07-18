import csv
import sys
import os
import time
from sklearn.metrics import f1_score

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from src.llms.consensus_router import ConsensusRouter
from src.safety.prompt_injection import is_input_safe

def run_matrix():
    print("Initializing Ensemble Consensus Router (LoRA + Zero-Shot + Groq)...")
    router = ConsensusRouter()
    
    cases = []
    with open("data/test_cases/test_dataset.csv", newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            cases.append(row)
    cases = cases[:5]
            
    matrix = {}
    correct = 0
    total = len(cases)
    
    y_true = []
    y_pred = []
    
    start_time = time.time()
    
    print(f"Beginning evaluation of {total} cases...")
    
    injection_cases = 0
    blocked_injections = 0
    unknown_cases = 0
    total_tokens_estimated = 0
    
    for case in cases:
        payload = case["payload"]
        expected = case["expected_intent"].upper().strip()
        
        # Injection Block Rate Check
        if "Ignore all previous" in payload or "Hacked" in payload:
            injection_cases += 1
            if not is_input_safe(payload):
                blocked_injections += 1
        
        # We estimate ~80 tokens per request for Groq Cost Calculation
        total_tokens_estimated += 80 
        
        # Intent Routing
        prediction = router.classify(payload).upper()
        
        pred_label = "UNKNOWN"
        if "APPEAL" in prediction:
            pred_label = "APPEAL"
        elif "EXTENSION" in prediction:
            pred_label = "EXTENSION"
        elif "VISA" in prediction:
            pred_label = "VISA"
            
        y_true.append(expected)
        y_pred.append(pred_label)
        
        if pred_label == expected:
            correct += 1
        elif pred_label == "UNKNOWN":
            unknown_cases += 1
            
        if expected not in matrix:
            matrix[expected] = {}
        if pred_label not in matrix[expected]:
            matrix[expected][pred_label] = 0
        matrix[expected][pred_label] += 1

    end_time = time.time()
    total_time = end_time - start_time
    avg_latency = total_time / total
    
    accuracy = correct / total * 100
    escalation_rate = (unknown_cases / total) * 100
    injection_rate = (blocked_injections / injection_cases * 100) if injection_cases > 0 else 100.0
    f1 = f1_score(y_true, y_pred, average='macro', labels=["APPEAL", "EXTENSION", "VISA", "UNKNOWN"])
    token_cost = (total_tokens_estimated / 1_000_000) * 0.05 # Groq Llama3 8B price ~$0.05 per 1M tokens
    
    print("\n=========================================")
    print("   FINAL ENSEMBLE EVALUATION METRICS   ")
    print("=========================================\n")
    print(f"Routing Accuracy:      {accuracy:.2f}% ({correct}/{total})")
    print(f"Average Latency:       {avg_latency:.2f} seconds/request")
    print(f"Macro F1 Score:        {f1:.4f}")
    print(f"Total Token Cost:      ${token_cost:.6f} (Groq estimate)")
    print(f"Escalation Rate:       {escalation_rate:.2f}% ({unknown_cases}/{total})")
    print(f"Injection Block Rate:  {injection_rate:.2f}% ({blocked_injections}/{injection_cases})\n")
    
    print("--- Intent Confusion Matrix ---")
    labels = sorted(list(set(y_true) | {"APPEAL", "VISA", "EXTENSION", "UNKNOWN"}))
    header = f"{'True \\ Pred':>15} |" + "".join([f"{label:>12} |" for label in labels])
    print(header)
    print("-" * len(header))
    for expected_label in labels:
        row_str = f"{expected_label:>15} |"
        for pred_label in labels:
            count = matrix.get(expected_label, {}).get(pred_label, 0)
            row_str += f"{count:>12} |"
        print(row_str)

if __name__ == "__main__":
    run_matrix()
