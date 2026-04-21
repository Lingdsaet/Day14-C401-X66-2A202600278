import asyncio
import os
import json
import random
from typing import List, Dict
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

# Configure GitHub Models (GPT-4o-mini)
client = AsyncOpenAI(
    base_url="https://models.inference.ai.azure.com",
    api_key=os.getenv("OPENAI_API_KEY")
)

async def generate_qa_from_text(text: str, num_pairs: int = 10) -> List[Dict]:
    """
    Sử dụng GPT-4o-mini (GitHub) để tạo các cặp QA.
    """
    prompt = f"""
    Bạn là một chuyên gia pháp lý và AI Tester. Dựa trên văn bản pháp lý sau đây, hãy tạo ra {num_pairs} cặp câu hỏi và trả lời (QA).
    
    Yêu cầu:
    1. Trả về kết quả dưới dạng JSON array, mỗi phần tử có:
       - "question": Câu hỏi dựa trên nội dung.
       - "expected_answer": Câu trả lời chính xác, đầy đủ dựa trên tài liệu.
       - "context": Đoạn trích dẫn ngắn từ tài liệu dùng để trả lời câu hỏi này.
       - "expected_retrieval_ids": [Một ID giả định dạng "chunk_X" dựa trên vị trí khối văn bản].
       - "metadata": {{"difficulty": "easy/medium/hard", "type": "fact-check/reasoning/adversarial"}}
    
    2. Phân bổ độ khó: 30% easy, 40% medium, 30% hard/adversarial.
    
    VĂN BẢN GỐC:
    {text}
    
    CHỈ TRẢ VỀ JSON ARRAY. KHÔNG GIẢI THÍCH GÌ THÊM.
    """
    
    for attempt in range(3):
        try:
            response = await client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are a legal expert AI. Output ONLY valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                model="gpt-4o-mini"
            )
            content = response.choices[0].message.content.strip()
            # Remove potential markdown fences
            if content.startswith("```"):
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            
            data = json.loads(content.strip())
            return data
        except Exception as e:
            print(f"Attempt {attempt+1} failed: {e}")
            await asyncio.sleep(2)
    return []

async def main():
    if not os.path.exists("data/source_corpus.txt"):
        print("Error: Missing data/source_corpus.txt. Run scratch/extract_data.py first.")
        return

    with open("data/source_corpus.txt", "r", encoding="utf-8") as f:
        full_text = f.read()

    # Split into chunks of reasonable size
    chunks = [c.strip() for c in full_text.split("---") if len(c.strip()) > 300]
    
    all_pairs = []
    print(f"Starting generation of test cases from {len(chunks)} chunks using GPT-4o-mini...")
    
    # Target: 50+ cases. With 6 chunks, we need ~9 per chunk.
    for i, chunk in enumerate(chunks):
        print(f"Processing chunk {i+1}/{len(chunks)}...")
        pairs = await generate_qa_from_text(chunk, num_pairs=10)
        
        # Consistent document IDs for the evaluator
        for p in pairs:
            p["expected_retrieval_ids"] = [f"chunk_{i+1}"]
            
        all_pairs.extend(pairs)
        print(f"  Got {len(pairs)} pairs. Total: {len(all_pairs)}")
        
        # Save incrementally
        os.makedirs("data", exist_ok=True)
        with open("data/golden_set.jsonl", "w", encoding="utf-8") as f:
            for pair in all_pairs:
                f.write(json.dumps(pair, ensure_ascii=False) + "\n")
        
        if len(all_pairs) >= 50:
            print("Reached target of 50 test cases.")
            break
        
        await asyncio.sleep(1) # GitHub Models might have different limits
    
    print(f"Success! Generated {len(all_pairs)} test cases. Saved to data/golden_set.jsonl")

if __name__ == "__main__":
    asyncio.run(main())
