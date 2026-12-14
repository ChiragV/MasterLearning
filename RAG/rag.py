"""RAG core: chunk -> (keyword | embed) retrieve -> grounded answer with citations.

L0 keyword retrieval is pure Python and runs anywhere (feel why embeddings exist).
L1 embedding retrieval goes through the central provider (shared/llm_provider.py);
it needs the endpoint — see repo STUCK.md. Every step prints [rag] payloads:
chunk sizes, top-k scores, and the exact context string sent to the model.
Run: .venv/bin/python RAG/rag.py
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared.llm_provider import get_provider  # noqa: E402

HERE = Path(__file__).resolve().parent
DOCS = HERE / "sample_docs"


def chunk_text(text: str, size: int = 220, overlap: int = 40) -> list[str]:
    chunks, i = [], 0
    text = " ".join(text.split())
    while i < len(text):
        chunks.append(text[i:i + size])
        i += max(1, size - overlap)
    print(f"[rag] chunked into {len(chunks)} chunks (size={size}, overlap={overlap})")
    return chunks


def load_chunks() -> list[dict]:
    out = []
    for path in sorted(DOCS.glob("*.md")):
        for j, c in enumerate(chunk_text(path.read_text())):
            out.append({"id": f"{path.stem}#{j}", "text": c})
    print(f"[rag] loaded {len(out)} chunks from {DOCS}")
    return out


def _tokens(s: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", s.lower()))


def keyword_retrieve(question: str, chunks: list[dict], k: int = 2) -> list[dict]:
    """L0: score by shared tokens. No embeddings, no model."""
    q = _tokens(question)
    scored = []
    for c in chunks:
        overlap = len(q & _tokens(c["text"]))
        score = overlap / math.sqrt(max(1, len(_tokens(c["text"]))))
        scored.append({**c, "score": round(score, 4), "overlap": overlap})
    scored.sort(key=lambda c: -c["score"])
    top = scored[:k]
    for c in top:
        print(f"[rag] keyword hit {c['id']} score={c['score']} overlap={c['overlap']}: {c['text'][:80]}...")
    return top


def embed_retrieve(question: str, chunks: list[dict], k: int = 2) -> list[dict]:
    """L1: provider embeddings + cosine. Needs the endpoint (STUCK.md)."""
    import numpy as np

    provider = get_provider()
    vectors = np.array(provider.embed([c["text"] for c in chunks]))
    qv = np.array(provider.embed([question])[0])
    sims = vectors @ qv / (np.linalg.norm(vectors, axis=1) * np.linalg.norm(qv) + 1e-9)
    order = sims.argsort()[::-1][:k]
    top = [{**chunks[i], "score": round(float(sims[i]), 4)} for i in order]
    for c in top:
        print(f"[rag] embed hit {c['id']} cosine={c['score']}: {c['text'][:80]}...")
    return top


def answer(question: str, chunks: list[dict], mode: str = "keyword", k: int = 2) -> str:
    hits = keyword_retrieve(question, chunks, k) if mode == "keyword" else embed_retrieve(question, chunks, k)
    context = "\n".join(f"[{h['id']}] {h['text']}" for h in hits)
    print(f"[rag] context sent to model:\n{context}")
    prompt = [
        {"role": "system", "content": "Answer using ONLY the context. Cite chunk ids like [parks#0]. "
                                      "If the context lacks the answer, say so."},
        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
    ]
    reply = get_provider().chat(prompt)
    print(f"[rag] model reply: {reply}")
    return reply


if __name__ == "__main__":
    print("== L0 keyword retrieval (no model needed) ==")
    chunks = load_chunks()
    keyword_retrieve("When does the museum close and is photography allowed?", chunks)
    print("\n== L1 grounded answer (needs endpoint — STUCK.md) ==")
    try:
        answer("When does the museum close?", chunks, mode="keyword")
    except Exception as e:
        print(f"[rag] answer step unavailable: {e}")
