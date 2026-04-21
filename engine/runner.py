import asyncio
import time
from typing import List, Dict, Any, Callable
from tqdm.asyncio import tqdm
from .llm_judge import LLMJudge
from .retrieval_eval import RetrievalEvaluator

class BenchmarkRunner:
    def __init__(self, concurrency_limit: int = 2):
        self.judge = LLMJudge()
        self.retrieval_eval = RetrievalEvaluator()
        self.semaphore = asyncio.Semaphore(concurrency_limit) # Control rate limits

    async def run_single_test(self, agent: Any, test_case: Dict) -> Dict:
        """
        Runs a single test case through the agent and evaluators.
        """
        async with self.semaphore:
            question = test_case["question"]
            ground_truth = test_case["expected_answer"]
            expected_retrieval = test_case.get("expected_retrieval_ids", [])
            
            start_time = time.time()
            
            # 1. Agent Query
            try:
                response = await agent.query(question)
                latency = time.time() - start_time
            except Exception as e:
                return {"error": str(e), "question": question}

            # 2. Retrieval Evaluation
            retrieved_ids = response.get("metadata", {}).get("sources", [])
            retrieval_metrics = self.retrieval_eval.calculate_hit_rate(retrieved_ids, expected_retrieval)
            
            # 3. LLM Judge Evaluation (Generation)
            # We pass the context used by the agent to check faithfulness
            context_used = "\n".join(response.get("contexts", []))
            
            judge_results = await self.judge.evaluate_multi_judge(
                question=question,
                answer=response["answer"],
                context=context_used,
                ground_truth=ground_truth
            )
            
            return {
                "question": question,
                "agent_answer": response["answer"],
                "ground_truth": ground_truth,
                "metrics": {
                    "latency": latency,
                    "hit_rate": retrieval_metrics,
                    "avg_score": judge_results["final_score"],
                    "agreement_rate": judge_results["agreement_rate"],
                    "faithfulness": judge_results["metrics"]["faithfulness"],
                    "relevancy": judge_results["metrics"]["relevancy"]
                },
                "judge_details": judge_results["judge_details"],
                "metadata": response.get("metadata", {})
            }

    async def run_batch(self, agent: Any, test_cases: List[Dict]) -> List[Dict]:
        """
        Runs a batch of test cases asynchronously with progress tracking.
        """
        tasks = [self.run_single_test(agent, tc) for tc in test_cases]
        results = []
        
        # Use tqdm for progress tracking
        for f in tqdm(asyncio.as_completed(tasks), total=len(tasks), desc=f"Benchmarking {agent.name}"):
            result = await f
            results.append(result)
            
        return results
