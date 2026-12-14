# RAG — retrieval-augmented generation

**Plain words:** instead of trusting the model's memory, fetch the relevant text first
and make it answer from that text, with citations.

**Behind the scenes:** chunk → score every chunk against the question → top-k context
string → prompt that forbids answering beyond the context. `rag.py` prints chunk sizes,
scores, and the exact context payload (`[rag] ...`).

**When NOT to use RAG:** the answer is already in the prompt (just send it), the corpus
is tiny (send all of it), or the data changes every second (query the source directly).

## Files

| File | What |
|---|---|
| `rag.py` | chunking, keyword retrieval (L0), embedding retrieval + grounded answer (L1) via central provider |
| `sample_docs/` | 3 tiny docs the demo retrieves over |
| `01_rag.ipynb` | Notebook: L0 keyword → L1 embeddings → L2 traces → L3 chunk/store choices → L5 retrieval-miss diagnosis |

## Ladder

L0 keyword search by hand → L1 embeddings + cosine → L2 print everything (scores/context) →
L3 chunk strategies and stores compared → L4 hybrid keyword+vector, rerank by combined score,
query rewriting (provider), PDF/table ingestion hook → L5 retrieval miss: diagnose from scores,
fix chunk size or k. Eval hook: `../RAGAs/` scores this module.

Run: `.venv/bin/python RAG/rag.py` (L0 runs anywhere; answering needs endpoint — STUCK.md).
