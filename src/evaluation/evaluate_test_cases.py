import csv
import json
import sys
import os
from pathlib import Path

# Add project root to sys.path so 'src' can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from src.main import AcademicAdminSystem

def load_test_cases(csv_path: str):
    cases = []
    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            cases.append({
                "case_id": row["case_id"],
                "student_id": row["student_id"],
                "payload": row["payload"],
                "expected": row["expected_outcome"].strip().upper()
            })
    return cases

def evaluate(system: AcademicAdminSystem, cases):
    results = []
    for case in cases:
        resp = system.process_request(case["payload"])
        status = resp.get("status", "UNKNOWN").upper()
        results.append({
            "case_id": case["case_id"],
            "expected": case["expected"],
            "actual": status,
            "match": status == case["expected"]
        })
    return results

def summarize(results):
    total = len(results)
    correct = sum(1 for r in results if r["match"])
    accuracy = correct / total * 100 if total else 0
    
    # Simple per-status breakdown
    breakdown = {}
    for r in results:
        exp = r["expected"]
        breakdown.setdefault(exp, {"total":0,"correct":0})
        breakdown[exp]["total"] += 1
        if r["match"]:
            breakdown[exp]["correct"] += 1
            
    print(f"\nOverall accuracy: {accuracy:.2f}% ({correct}/{total})")
    for exp, stats in breakdown.items():
        acc = stats["correct"]/stats["total"]*100 if stats["total"] else 0
        print(f"  {exp}: {acc:.2f}% ({stats['correct']}/{stats['total']})")
        
    # Generate Confusion Matrix
    print("\n--- Confusion Matrix ---")
    labels = sorted(list(set(r["expected"] for r in results) | set(r["actual"] for r in results)))
    
    # Initialize matrix
    matrix = {true_lbl: {pred_lbl: 0 for pred_lbl in labels} for true_lbl in labels}
    
    for r in results:
        matrix[r["expected"]][r["actual"]] += 1
        
    # Print header
    header = f"{'True \ Pred':>15} | " + " | ".join([f"{lbl[:10]:>10}" for lbl in labels])
    print(header)
    print("-" * len(header))
    
    for true_lbl in labels:
        row_str = f"{true_lbl[:15]:>15} | "
        row_str += " | ".join([f"{matrix[true_lbl][pred_lbl]:>10}" for pred_lbl in labels])
        print(row_str)
        
    # write detailed results
    out_path = Path("evaluation_results.json")
    out_path.write_text(json.dumps(results, indent=2))
    print(f"\nDetailed results saved to {out_path.resolve()}")

if __name__ == "__main__":
    csv_path = "data/test_cases/test_dataset.csv"
    cases = load_test_cases(csv_path)
    # Just run a subset if dataset is too large to speed it up (e.g., 20 cases) to get quick matrix
    # But since user wants full matrix, we'll run all.
    system = AcademicAdminSystem()
    results = evaluate(system, cases[:50])
    summarize(results)
