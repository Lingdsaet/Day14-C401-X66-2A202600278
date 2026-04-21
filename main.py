import asyncio
import json
import os
import time
from agent.main_agent import MainAgent
from engine.runner import BenchmarkRunner
from typing import Dict, List, Tuple

async def run_benchmark_with_results(agent_version: str, num_cases: int = 5) -> Tuple[List[Dict], Dict]:
    agent = MainAgent(version=agent_version)
    runner = BenchmarkRunner(concurrency_limit=1)
    
    # Load golden set
    if not os.path.exists("data/golden_set.jsonl"):
        print("Error: Missing data/golden_set.jsonl")
        return [], {}

    test_cases = []
    with open("data/golden_set.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            test_cases.append(json.loads(line))
            if len(test_cases) >= num_cases:
                break

    print(f"Starting Benchmark for {agent.name} ({len(test_cases)} cases)...")
    results = await runner.run_batch(agent, test_cases)
    
    total = len(results)
    if total == 0: return [], {}

    # Aggregate Metrics
    metrics = {
        "avg_score": sum(r["metrics"]["avg_score"] for r in results if "error" not in r) / total,
        "hit_rate": sum(r["metrics"]["hit_rate"] for r in results if "error" not in r) / total,
        "agreement_rate": sum(r["metrics"]["agreement_rate"] for r in results if "error" not in r) / total,
        "faithfulness": sum(r["metrics"]["faithfulness"] for r in results if "error" not in r) / total,
        "relevancy": sum(r["metrics"]["relevancy"] for r in results if "error" not in r) / total,
        "latency": sum(r["metrics"]["latency"] for r in results if "error" not in r) / total
    }
    
    summary = {
        "metrics": metrics,
        "metadata": {
            "total": total,
            "version": agent.version,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
    }
    
    os.makedirs("reports", exist_ok=True)
    with open(f"reports/summary_{agent.version}.json", "w") as f:
        json.dump(summary, f, indent=4)
        
    return results, summary

def run_regression_gate(v1_meta: Dict, v2_meta: Dict):
    print("\n--- REGRESSION ANALYSIS ---")
    print(f"{'Metric':<20} | {'V1 (Base)':<10} | {'V2 (Opt)':<10} | {'Delta':<10}")
    print("-" * 60)
    
    metrics_to_compare = ["avg_score", "hit_rate", "faithfulness", "relevancy", "latency"]
    regressions = []
    
    for m in metrics_to_compare:
        val1 = v1_meta["metrics"][m]
        val2 = v2_meta["metrics"][m]
        delta = val2 - val1
        print(f"{m:<20} | {val1:<10.2f} | {val2:<10.2f} | {delta:<10.2f}")
        
        # Penalize if score drops or latency increases significantly (>1s)
        if m != "latency" and delta < -0.1:
            regressions.append(m)
        if m == "latency" and delta > 1.0:
            regressions.append(m)

    if regressions:
        print(f"\nDECISION: RELEASE BLOCKED (Regression in: {', '.join(regressions)})")
    elif v2_meta["metrics"]["avg_score"] < 3.5:
        print(f"\nDECISION: RELEASE BLOCKED (Quality too low: {v2_meta['metrics']['avg_score']:.2f})")
    else:
        print("\nDECISION: RELEASE APPROVED")

async def main():
    # 1. Baseline Run (Small sample for stability)
    v1_results, v1_summary = await run_benchmark_with_results("v1", num_cases=5)
    
    # 2. Optimized Run
    v2_results, v2_summary = await run_benchmark_with_results("v2", num_cases=5)
    
    if not v1_summary or not v2_summary:
        print("Error: Benchmark failed to generate results.")
        return

    # 3. Decision
    run_regression_gate(v1_summary, v2_summary)

    # 4. Save final combined results
    with open("reports/benchmark_results.json", "w", encoding="utf-8") as f:
        json.dump({"v1": v1_results, "v2": v2_results}, f, ensure_ascii=False, indent=2)
    
    # Legacy summary.json for check_lab.py compatibility
    with open("reports/summary.json", "w", encoding="utf-8") as f:
        json.dump(v2_summary, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    asyncio.run(main())
