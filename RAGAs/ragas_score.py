"""RAGAs core: L0 hand judging first, then RAGAS metrics via the central provider.

L0 runs anywhere: score 3 answers by hand against the retrieved context (rubric printed).
L1 needs the endpoint twice over (judge LLM + embeddings) — it goes through
shared/llm_provider.py (via Langchain/central_chat_model.py) and fails loudly until
the endpoint exists (repo STUCK.md). No hand-written scores are ever presented as RAGAS.
Run: .venv/bin/python RAGAs/ragas_score.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "Langchain"))

CASES = [
    {"question": "When does the museum close?",
     "context": "The museum is open Tuesday to Sunday, 10am to 6pm.",
     "answer": "The museum closes at 6pm.", "reference": "6pm"},
    {"question": "Is photography allowed in the museum?",
     "context": "Photography is allowed without flash.",
     "answer": "Yes, but no flash.", "reference": "yes, without flash"},
    {"question": "When does the library open?",
     "context": "The library opens at 9am on weekdays.",
     "answer": "The museum opens at 10am.", "reference": "9am on weekdays"},
]


def hand_judge(cases=CASES) -> None:
    """L0: you are the judge. Criteria: faithful (supported by context) + relevant."""
    print("[ragas] L0 hand judging (learning what the metrics mean before automating)")
    for c in cases:
        words = [w.strip(".,") for w in c["answer"].lower().split()]
        faithful = all(w in c["context"].lower() for w in words if len(w) > 3)
        relevant = c["reference"].lower().split()[0] in c["answer"].lower()
        verdict = "supported" if (faithful and relevant) else "NOT supported"
        print(f"[ragas] Q={c['question']!r} A={c['answer']!r} -> {verdict} "
              f"(faithful={faithful}, relevant={relevant}, expected~{c['reference']!r})")


def ragas_evaluate():
    """L1: real RAGAS metrics. Judge + embeddings come from the central provider."""
    from ragas import EvaluationDataset, SingleTurnSample, evaluate
    from ragas.llms import LangchainLLMWrapper
    from ragas.metrics import Faithfulness, ResponseRelevancy
    from ragas.embeddings import LangchainEmbeddingsWrapper
    from langchain_core.embeddings import Embeddings

    from central_chat_model import CentralProviderChatModel

    class CentralEmbeddings(Embeddings):
        def embed_query(self, text):
            from shared.llm_provider import get_provider
            return get_provider().embed([text])[0]

        def embed_documents(self, texts):
            from shared.llm_provider import get_provider
            return get_provider().embed(texts)

    samples = [SingleTurnSample(user_input=c["question"], retrieved_contexts=[c["context"]],
                                response=c["answer"], reference=c["reference"]) for c in CASES]
    dataset = EvaluationDataset(samples=samples)
    print("[ragas] L1 evaluating with RAGAS (Faithfulness, ResponseRelevancy)...")
    result = evaluate(dataset, metrics=[Faithfulness(), ResponseRelevancy()],
                      llm=LangchainLLMWrapper(CentralProviderChatModel()),
                      embeddings=LangchainEmbeddingsWrapper(CentralEmbeddings()))
    print("[ragas] scores:", result.to_pandas().to_string())
    return result


if __name__ == "__main__":
    hand_judge()
    print("\nL1 needs the endpoint (judge + embeddings) — see STUCK.md:")
    try:
        ragas_evaluate()
    except Exception as e:
        print(f"[ragas] L1 unavailable until endpoint configured: {type(e).__name__}: {str(e)[:300]}")
