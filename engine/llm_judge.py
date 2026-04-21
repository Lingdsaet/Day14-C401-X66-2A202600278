import asyncio
import os
import json
import google.generativeai as genai
from typing import Dict, Any, List
from dotenv import load_dotenv

load_dotenv()

class LLMJudge:
    def __init__(self):
        # Configure Gemini 2.0 Flash (Google API) for higher quota
        genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
        self.model = genai.GenerativeModel('gemini-2.0-flash')

    async def _evaluate_metrics(self, question: str, answer: str, context: str, ground_truth: str, role: str) -> Dict[str, float]:
        """
        Evaluate metrics using Gemini via Google API.
        """
        prompt = f"""
        You are a {role}. Evaluate the following RAG system response.
        
        Question: {question}
        Context: {context}
        Ground Truth: {ground_truth}
        AI Answer: {answer}
        
        Provide scores from 1.0 to 5.0 for:
        1. Accuracy: How well the answer matches the Ground Truth.
        2. Faithfulness: Is the answer derived ONLY from the provided context? (5.0 if true, 1.0 if hallucinated outside context).
        3. Relevancy: How well does the answer address the user's question?
        
        Output JSON: {{"accuracy": x.x, "faithfulness": x.x, "relevancy": x.x}}
        """
        
        try:
            # Use to_thread for blocking genai call
            response = await asyncio.to_thread(self.model.generate_content, prompt)
            content = response.text.strip()
            # Clean JSON
            if "```" in content:
                content = content.split("```")
                # Handle cases with multiple code blocks or no language tag
                for part in content:
                    if "accuracy" in part:
                        content = part
                        if content.startswith("json"): content = content[4:]
                        break
                else: content = content[0]
            
            scores = json.loads(content.strip())
            return {k: min(max(float(v), 1.0), 5.0) for k, v in scores.items() if k in ["accuracy", "faithfulness", "relevancy"]}
        except Exception as e:
            print(f"[{role}] Evaluation error: {e}")
            return {"accuracy": 3.0, "faithfulness": 3.0, "relevancy": 3.0}

    async def evaluate_multi_judge(self, question: str, answer: str, context: str, ground_truth: str) -> Dict[str, Any]:
        """
        Consensus using dual personas on Gemini.
        """
        # Run in sequence or limited concurrency for Gemini Free Tier (15 RPM)
        m1 = await self._evaluate_metrics(question, answer, context, ground_truth, "Strict Legal Expert")
        await asyncio.sleep(1) # Small delay to respect 15 RPM
        m2 = await self._evaluate_metrics(question, answer, context, ground_truth, "Helpful AI Assistant")
        
        final_scores = {}
        for key in ["accuracy", "faithfulness", "relevancy"]:
            final_scores[key] = (m1[key] + m2[key]) / 2
            
        overall = sum(final_scores.values()) / len(final_scores)
        diff = abs(m1["accuracy"] - m2["accuracy"])
        agreement = 1.0 if diff <= 1.0 else 0.5
        
        return {
            "final_score": overall,
            "metrics": final_scores,
            "agreement_rate": agreement,
            "judge_details": {"judge_1": m1, "judge_2": m2},
            "reasoning": "High consensus" if agreement == 1.0 else "Divergent evaluation"
        }
