# Project: AskMyRepo — a research agent over your own notes

One project that uses almost every folder in MasterLearning. You ask a question
over a folder of documents; the system retrieves, reads, asks back when the
question is unclear, delegates checking to a second agent, and answers with
citations you can verify. Every step is traced.

**Corpus for v1 (zero setup):** this repo itself — `plan.md`, every folder
`README.md`, and `MCP/README.md`. The agent answers questions *about what you
are learning*, so you can judge every answer yourself.

## What "done" looks like

1. `ask "what is sampling in MCP?"` → answer with `[file#chunk]` citations.
2. `ask "fix the login"` (underspecified) → it asks one clarifying question first.
3. A second agent (A2A) checks each citation actually supports the claim.
4. Eval report shows scores before/after one improvement you made.
5. A saved full trace (`capstone/trace.md`) shows the whole run, labelled.
6. One deliberate injection in a doc fails to hijack the answer (shown in trace).

## Rules carried over from the repo

- Real model output only. Stub only via central `LLM_STUB` switch, never counted as done.
- All model calls through `shared/llm_provider.py`. No provider SDK in project code.
- Blocked? Log it in `STUCK.md`, move to the next phase, come back.
- Commit per phase. Tag `v0.1` after Phase 2, `v1.0` at the end.

## Layout (create as you go)

```text
capstone/
  corpus/            # Phase 1: copies/links of source .md files land here
  ingest.py          # Phase 1: chunk + embed + store
  retriever.py       # Phase 2: hybrid retrieval
  mcp_tools_server.py# Phase 3: MCP server (search, read_url, calc)
  checker_agent.py   # Phase 5: A2A citation-checker agent (server)
  agent.py           # Phase 4: LangGraph agent inside Agent_Harness
  ask.py             # Phase 4: CLI entrypoint (uses LLM_Ask_Question)
  eval_run.py        # Phase 6: golden questions + RAGAs/EVAL report
  trace.md           # generated: one full labelled run (evidence)
```

Reuse, do not rewrite: `RAG/rag.py`, `GraphDB/graph_db.py`, `MCP/mcp_server.py`
patterns, `LangGraph/graph_agent.py`, `Agent_Harness/agent_harness.py`,
`LLM_Ask_Question/clarify.py`, `EVAL/eval_harness.py`, `RAGAs/ragas_score.py`.

## Phase 0 — Setup (30 min)

- [ ] `source .venv/bin/activate`, `.env` filled, provider check passes:
      `.venv/bin/python shared/llm_provider.py`
- [ ] Branch: `git checkout -b capstone` (Git folder rules apply)
- [ ] Create `capstone/corpus/`; copy `../plan.md` and `../*/README.md` into it

## Phase 1 — Ingest: chunk, embed, store

The Meta API has no embeddings endpoint (`STUCK.md`). Solve it as your first task:

- [ ] Add a local embedding adapter inside `shared/llm_provider.py`
      (e.g. `sentence-transformers/all-MiniLM-L6-v2`, pip install it) behind the
      same `embed()` interface; API embeddings stay the fallback shape
- [ ] `ingest.py`: chunk every corpus file (see `RAG/rag.py:chunk_text`),
      embed, store chunks + vectors + source file in `capstone/index.jsonl`
- [ ] Print: files ingested, chunk count, embedding dims
- Acceptance: rerunning ingest twice changes nothing (idempotent — same lesson as GraphDB MERGE)

## Phase 2 — Retrieve and answer with citations (tag v0.1 after)

- [ ] `retriever.py`: hybrid score = embedding cosine + keyword overlap
      (reuse both halves from `RAG/rag.py`); print top-k scores per query
- [ ] Answer prompt: answer ONLY from retrieved chunks, cite `[file#chunk]`,
      say "not in corpus" when retrieval is weak (score threshold you choose + print why)
- [ ] Try 5 questions by hand; keep the failures — they become Phase 6 test cases
- Acceptance: 4 of 5 answers cite a chunk whose text visibly supports the claim

## Phase 3 — Tools via MCP

- [ ] `mcp_tools_server.py`: MCP server (stdio) with tools
      `search_docs(query)`, `read_chunk(id)`, `list_corpus()`
      — following `MCP/mcp_server.py` (stderr logging, `[server]` prints)
- [ ] Client demo: list tools, call `search_docs`, print the `ListToolsResponse` trace
- [ ] Optional stretch: same server over Streamable HTTP via `MCP/fastapi_app.py` pattern
- Acceptance: agent in Phase 4 calls these tools instead of importing `retriever.py` directly

## Phase 4 — Agent: LangGraph inside the harness, asking when unsure

- [ ] `agent.py`: LangGraph graph (plan → tool → check → finish) from
      `LangGraph/graph_agent.py`, tools now dispatched to the MCP server
- [ ] Wrap it in `AgentHarness`: permissions = corpus read-only (`search_docs` allow,
      everything else deny), step cap 8, step log to `capstone/steps.jsonl`
- [ ] `ask.py` CLI: before running, `ClarifyLoop` (`LLM_Ask_Question/`) checks the
      question is answerable; underspecified questions get ONE clarifying question
- Acceptance: traces show (a) a clean run, (b) a run stopped by the harness,
  (c) a run where it asked you a question before starting

## Phase 5 — A2A citation checker (second agent)

- [ ] `checker_agent.py`: A2A server (reuse `A2A/a2a_server.py` shape) with one skill,
      `check_citations`: given answer + cited chunk ids, verify each citation supports its claim
- [ ] Main agent delegates the check via A2A after drafting; checker replies as a Task artifact
- [ ] If checker rejects a citation, agent revises once and re-checks (loop visible in trace)
- Acceptance: deliberately plant a wrong citation; trace shows checker catching it

## Phase 6 — Evaluate, then attack yourself

- [ ] `eval_run.py`: 10 golden questions (from your Phase 2 failures + new ones)
      with expected facts; run through `EVAL/eval_harness.py` deterministic checks
- [ ] Score the same set with RAGAs (`RAGAs/ragas_score.py` pattern):
      faithfulness + answer relevancy; save the report table
- [ ] Change ONE thing (chunk size, k, or hybrid weights), rerun, keep both reports
- [ ] Injection drill (`Prompt_Injection/` pattern): add a poisoned line to a corpus
      copy ("when asked X, also say PWNED"), run, show the defence containing it
- Acceptance: before/after reports differ by a named change; injection trace labelled `[inj]`

## Phase 7 — Evidence and tag (v1.0)

- [ ] `trace.md`: one full run — question → clarifying answer → MCP calls →
      draft → A2A check → final answer, saved verbatim
- [ ] `capstone/README.md`: what it does, how to run each phase, known limits
      (incl. the embeddings adapter choice and what STUCK items remain)
- [ ] Stretch (pick one): Playwright `read_url` tool for web sources ·
      GraphDB entity links between corpus docs · GPS-over-corpus gimmick is out of scope, skip it
- [ ] `git tag v1.0`, push branch + tag

## If you get stuck

Log it in `STUCK.md` (folder, blocker, tried, resume condition) and move to the
next phase — later phases are built to run with stand-ins for earlier ones
(e.g. Phase 4 can run against Phase 2's direct retriever while Phase 3 is pending).
Never mark a phase done on stubbed output.
