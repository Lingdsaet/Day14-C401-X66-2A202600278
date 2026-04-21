from datasets import load_dataset
import os

print("Loading dataset isaacus/legal-rag-qa...")
try:
    # Use trust_remote_code=True if needed
    corpus = load_dataset("isaacus/legal-rag-qa", name="corpus", split="test", trust_remote_code=True)
    # Get first 5 items
    items = list(corpus)[:5]
    contexts = [item['text'] for item in items]
    
    os.makedirs("data", exist_ok=True)
    with open("data/source_corpus.txt", "w", encoding="utf-8") as f:
        f.write("\n\n---\n\n".join(contexts))
    
    print(f"Successfully saved {len(contexts)} contexts to data/source_corpus.txt")
except Exception as e:
    print(f"Error loading dataset: {e}")
    # Fallback context if dataset fails
    sample = "The legal framework for AI evaluation involves several layers of compliance. First, data privacy must be ensured under GDPR and equivalent local laws. Second, the performance of the AI must be audited for bias and fairness. Third, the transparency of the decision-making process is critical for judicial review."
    os.makedirs("data", exist_ok=True)
    with open("data/source_corpus.txt", "w", encoding="utf-8") as f:
        f.write(sample)
    print("Saved fallback sample to data/source_corpus.txt")
