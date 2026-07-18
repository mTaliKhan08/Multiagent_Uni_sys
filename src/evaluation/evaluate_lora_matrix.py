import csv
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from src.llms.groq_router import GroqRouter

def run_matrix():
    router = GroqRouter()
    
    cases = []
    with open("data/test_cases/test_dataset.csv", newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            cases.append(row)
            
    matrix = {}
    correct = 0
    
    test_cases = cases
    total = len(test_cases)
    
    for case in test_cases:
        payload = case["payload"]
        expected = case["expected_intent"].upper().strip()
        
        # Predict using LoRA
        prediction = router.classify(payload).upper()
        
        # Map prediction to known labels based on keywords
        pred_label = "UNKNOWN"
        if "APPEAL" in prediction:
            pred_label = "APPEAL"
        elif "VISA" in prediction or "IMMIGRATION" in prediction:
            pred_label = "VISA"
        elif "EXTENSION" in prediction or "GRADING" in prediction:
            pred_label = "EXTENSION"
            
        if pred_label == expected:
            correct += 1
            
        if expected not in matrix:
            matrix[expected] = {}
        if pred_label not in matrix[expected]:
            matrix[expected][pred_label] = 0
        matrix[expected][pred_label] += 1

    print(f"Groq Cloud Router Classification Accuracy: {correct/total*100:.2f}% ({correct}/{total})\n")
    print("--- Intent Confusion Matrix ---")
    labels = sorted(list(set([c["expected_intent"].upper().strip() for c in cases]) | {"APPEAL", "VISA", "EXTENSION", "UNKNOWN"}))
    
    header = f"{'True \\ Pred':>15} | " + " | ".join([f"{lbl[:10]:>10}" for lbl in labels])
    print(header)
    print("-" * len(header))
    
    for true_lbl in labels:
        if true_lbl not in matrix: continue
        row_str = f"{true_lbl[:15]:>15} | "
        row_str += " | ".join([f"{matrix[true_lbl].get(pred_lbl, 0):>10}" for pred_lbl in labels])
        print(row_str)

if __name__ == "__main__":
    print("Evaluating LoRA Router intents on 113 test cases (Offline mode)...")
    run_matrix()
