import json
import os

def validate_lab():
    print("Checking submission format...")

    required_files = [
        "reports/summary.json",
        "reports/benchmark_results.json",
        "analysis/failure_analysis.md"
    ]

    # 1. Check existence
    missing = []
    for f in required_files:
        if os.path.exists(f):
            print(f"Found: {f}")
        else:
            print(f"Missing: {f}")
            missing.append(f)

    if missing:
        print(f"\nMissing {len(missing)} files. Please fix.")
        return

    # 2. Check summary.json
    try:
        with open("reports/summary.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: summary.json is not valid JSON: {e}")
        return

    if "metrics" not in data or "metadata" not in data:
        print("Error: summary.json missing required fields.")
        return

    metrics = data["metrics"]

    print(f"\n--- Stats ---")
    print(f"Total cases: {data['metadata'].get('total', 'N/A')}")
    print(f"Avg Score: {metrics.get('avg_score', 0):.2f}")

    # Checks
    if "hit_rate" in metrics:
        print(f"Retrieval Metrics found (Hit Rate: {metrics['hit_rate']*100:.1f}%)")
    else:
        print(f"WARNING: hit_rate missing.")

    if "agreement_rate" in metrics:
        print(f"Multi-Judge Metrics found (Agreement Rate: {metrics['agreement_rate']*100:.1f}%)")
    else:
        print(f"WARNING: agreement_rate missing.")

    if data["metadata"].get("version"):
        print(f"Agent version found (Regression Mode)")

    print("\nLab is ready for grading!")

if __name__ == "__main__":
    validate_lab()
