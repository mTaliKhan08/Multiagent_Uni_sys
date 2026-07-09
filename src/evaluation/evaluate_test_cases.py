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
    # simple per-status breakdown
    breakdown = {}
    for r in results:
        exp = r["expected"]
        breakdown.setdefault(exp, {"total":0,"correct":0})
        breakdown[exp]["total"] += 1
        if r["match"]:
            breakdown[exp]["correct"] += 1
    print(f"Overall accuracy: {accuracy:.2f}% ({correct}/{total})")
    for exp, stats in breakdown.items():
        acc = stats["correct"]/stats["total"]*100 if stats["total"] else 0
        print(f"  {exp}: {acc:.2f}% ({stats['correct']}/{stats['total']})")
    # write detailed results
    out_path = Path("evaluation_results.json")
    out_path.write_text(json.dumps(results, indent=2))
    print(f"Detailed results saved to {out_path.resolve()}")

if __name__ == "__main__":
    csv_path = "data/test_cases/test_dataset.csv"
    cases = load_test_cases(csv_path)
    system = AcademicAdminSystem()
    results = evaluate(system, cases)
    summarize(results)
