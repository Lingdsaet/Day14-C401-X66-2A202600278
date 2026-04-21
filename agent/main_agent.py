import asyncio
import os
from openai import AsyncOpenAI
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

class MainAgent:
    def __init__(self, version: str = "v1"):
        self.version = version
        self.name = f"LegalSupport-{version}"
        
        # Configure GitHub Models (GPT-4o-mini)
        self.client = AsyncOpenAI(
            base_url="https://models.inference.ai.azure.com",
            api_key=os.getenv("OPENAI_API_KEY") # GitHub Token
        )
        
        # Load corpus for simulated retrieval
        self.corpus_chunks = []
        if os.path.exists("data/source_corpus.txt"):
            with open("data/source_corpus.txt", "r", encoding="utf-8") as f:
                self.corpus_chunks = [c.strip() for c in f.read().split("---") if c.strip()]

    async def _retrieve(self, question: str) -> List[Dict]:
        if not self.corpus_chunks:
            return []
        
        if self.version == "v1":
            # Baseline: Always take first chunk
            return [{"id": "chunk_1", "text": self.corpus_chunks[0]}]
        else:
            # Optimized V2: Keywords overlap + Fallback
            q_words = set(question.lower().split())
            best_chunk_idx = 0
            max_overlap = -1
            
            for i, chunk in enumerate(self.corpus_chunks):
                chunk_words = set(chunk.lower().split())
                overlap = len(q_words.intersection(chunk_words))
                if overlap > max_overlap:
                    max_overlap = overlap
                    best_chunk_idx = i
            
            return [{"id": f"chunk_{best_chunk_idx+1}", "text": self.corpus_chunks[best_chunk_idx]}]

    async def query(self, question: str) -> Dict:
        retrieved = await self._retrieve(question)
        context = "\n".join([r["text"] for r in retrieved])
        retrieved_ids = [r["id"] for r in retrieved]
        
        if self.version == "v1":
            prompt = f"Answer this question based on context: {question}\nContext: {context}"
        else:
            prompt = f"You are a senior legal assistant. Use the following context: {context}\nQuestion: {question}"
        
        try:
            response = await self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model="gpt-4o-mini"
            )
            answer = response.choices[0].message.content.strip()
        except Exception as e:
            answer = f"Error: {e}"
            
        return {
            "answer": answer,
            "contexts": [r["text"] for r in retrieved],
            "metadata": {
                "version": self.version,
                "model": "gpt-4o-mini",
                "sources": retrieved_ids
            }
        }

if __name__ == "__main__":
    agent = MainAgent(version="v2")
    async def test():
        resp = await agent.query("What is the burden of proof in a civil case?")
        print(resp["answer"])
    asyncio.run(test())
