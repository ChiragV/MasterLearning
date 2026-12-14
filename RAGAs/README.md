# RAGAs — scoring a RAG system

**Plain words:** RAGAS grades answers automatically: is it faithful to the retrieved
context, relevant to the question, and does retrieval bring the right context at all?

**Behind the scenes:** a judge LLM receives the question, context, and answer and
decomposes the answer into claims checked against context (faithfulness), plus
embedding-based relevancy. `ragas_score.py` prints the hand-judged expectation first,
so a suspicious metric has something to be compared against.

**When NOT to trust it:** tiny test sets, a judge from the same family as the answerer
(shared blind spots), or scores without reading failures. Metrics rank variants; they do not certify truth.

## Files

| File | What |
|---|---|
| `ragas_score.py` | L0 hand rubric (runs) → L1 RAGAS `evaluate()` with judge/embeddings via central provider (needs endpoint) |
| `01_ragas.ipynb` | Notebook: hand-judge 3 cases → RAGAS → golden-set building → metric-vs-human disagreement hunt |

Scoring target: `../RAG/` over its `sample_docs/`.

Run: `.venv/bin/python RAGAs/ragas_score.py`
