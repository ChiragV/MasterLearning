# MasterLearning — Plan

## What this is

One folder per concept but it can have subfolder if required. Every folder teaches its concept the same way:
short, but complete. Basic to advanced. Nothing is theory-only.

**Rule for every lesson:** explain it three ways —

1. **Plain words** (one line, no jargon).
2. **Behind the scenes** (what actually happens, step by step, what is called when).
3. **Running code** (print everything, see it happen).

Plus one comparison: **without the framework** (raw / by hand) vs **with it**.
That is how you learn what the framework saves you from doing yourself.

## Global format — same in every folder

Each folder gets these files:

| File | Purpose |
|---|---|
| `README.md` | What, why, when to use it, when NOT to use it. Map of the ladder below. |
| `01_*.ipynb` … | Notebook lessons, basic → advanced. Each cell prints, never just shows. |
| `*.py` | Real classes / programs when a notebook is the wrong shape (e.g. MCP server + client classes). |
| `exercise/` | One small challenge per level, with a check you can run yourself. |

### The ladder inside every folder

| Level | Name | What it must contain |
|---|---|---|
| L0 | Raw / without framework | The concept by hand, no library magic. Shows the problem. |
| L1 | Basic | Smallest working example with the standard library/tool. |
| L2 | Behind the scenes | Lifecycle, message flow, who calls whom and when. Logging everywhere. |
| L3 | Multiple ways | Same task done 2–3 ways. Compare: lines, speed, limits, when to pick which. |
| L4 | Advanced | The parts people skip: auth, errors, retries, streaming, security, scale. |
| L5 | Real use + break it | One realistic task, then break it on purpose and fix it. |


### Depth tiers — not every folder goes equally deep

Every folder still runs L0→L5 and shows at least one advanced concept (L4) that lifts
you from basics to higher-level understanding. Depth beyond that varies:

| Tier | Folders | What it means |
|---|---|---|
| Deep | `MCP/`, `A2A/`, `RAG/`, `LangGraph/`, `AI_Tool_calling/` | Full L0–L5, several L3 ways, rich L4, break-it lab. |
| Standard | `Agent_Loop/`, `Langchain/`, `LLM_Ask_Question/`, `Agent_Harness/`, `GraphDB/`, `ML/`, `Playwright/`, `ComputerUse/`, `RAGAs/`, `EVAL/`, `Prompt_Injection/`, `Git/` | Full ladder, one or two L3 ways, solid L4 highlights. |
| Light | `GPS_and_Maps/` | Basics plus a taste of advanced; explicitly not deep. |

### Behind-the-scenes standard (applies everywhere)

- Print/traces at **every** entry point: client side, server side, each handler, each callback.
- Show the **payload**, not just "it worked" — request in, response out.
- Label prints: `[client] …`, `[server] …`, `[tool] …`, `[agent] …`.
- One diagram in the README: who talks to whom, in what order.
- A "when is this called?" note for every method/handler you use.

### Environment — local venv

- Python comes from Homebrew. Brew's `python3` here is 3.15.3, which is too new for some
  library wheels, so install a mature release and build the venv from it:
  `brew install python@3.12`, then `python3.12 -m venv .venv` at repo root.
  Activate with `source .venv/bin/activate`. System `/usr/bin/python3` (3.9.6) is never used.
- `requirements.txt` per folder (only what that folder needs), plus a root one.
- Secrets only in `.env` (git-ignored). Real model output is the default everywhere.
  No fake output, fake data passed off as real, or per-folder dummy keys — see the stub rule below.

### Model provider — central and model-agnostic

No folder talks to a model SDK directly. One parent-level module owns all model access,
so swapping provider or model is a config change, never a rewrite across 18 folders.

- Location: `shared/llm_provider.py` at repo root (imported by every folder).
- Interface (the only surface lessons use): `chat()`, `chat_with_tools()`, `structured()`, `embed()`, `stream()`.
- Adapters behind the interface: `MuseEmberAdapter` (default, see below), and later
  OpenAI / Anthropic / Ollama adapters added by the same shape.
- Config in `.env`: `MODEL_PROVIDER=muse-ember-1.1`, `MODEL_BASE_URL=…`, `MODEL_API_KEY=…`.
- Default assumption: **`muse-ember-1.1`** is the model. Caveat: this assumes a reachable
  endpoint + key for it from the local venv. Verify at scaffold time. If it is not directly
  callable, that is a stuck item (log it per the stuck rule below and move on) — do not
  paper over it with fake output inside lessons.

### Stub rule — one master switch, never per-folder fakes

- A stub, when truly unavoidable (e.g. endpoint down mid-lesson), exists **only** behind
  one central switch in `shared/llm_provider.py`, set in `.env` as `LLM_STUB=off` (default)
  or `LLM_STUB=on`. No folder may define its own fake outputs, canned replies, or dummy keys.
- With `LLM_STUB=on`, every stubbed reply prints `[stub]` and the run does **not** count
  as validation. With `LLM_STUB=off` (the norm), a missing endpoint fails loudly.
- Turning the stub on is a deliberate, recorded decision (note it in `STUCK.md`), never a silent default.

### Stuck rule — log it in MD, move on

- When blocked (endpoint unreachable, package unavailable, dataset missing, API behaviour unclear),
  do not stall and do not fake a pass. Append one entry to root `STUCK.md`:
  date, folder, what is blocked, what was tried, resume condition.
- Then move on to the next folder/lesson and keep momentum. `STUCK.md` is reviewed and
  cleared top-down whenever its resume conditions become possible. A folder with an open
  stuck entry is "in progress", never marked done.

### Notebook vs `.py` rule

- Notebook first: exploration, plots, step-by-step prints.
- `.py` class/program when it is a long-lived thing with a lifecycle
  (server, client, agent loop, browser driver) — notebooks hide lifecycle bugs.
- If both exist, the notebook imports the `.py` file. One source of truth.

---

## `MCP/` — deep folder (detail lives in `MCP/README.md`, not here)

Outline only: L0 tool calling by hand without MCP → raw JSON-RPC and `ListToolsRequest`/`ListToolsResponse`
(when called, by whom) → SDK server/client `.py` classes with `[client]`/`[server]` prints →
FastAPI door + MCP door, and FastAPI-without-MCP comparison → stdio, Streamable HTTP, WebSocket →
tools vs resources vs prompts → sampling, elicitation, authentication → break-it lab.
Full detail, tables, and checklist: `MCP/README.md`.

## `A2A/` — deep folder (agent-to-agent protocol)

MCP connects an agent to **tools**. A2A connects an agent to **another agent**.
Same teaching shape as MCP (outline in root plan, detail in `A2A/README.md` when built): L0 by hand → L2 traces → L3 multiple ways → L4 advanced → L5 break it.

### L0 — Without A2A: agents talking by hand

- Agent B is just a FastAPI endpoint / a Python function you call directly.
- You invent the payloads, the status field, the error shape. It works — until a second client arrives.
- Print every payload. Notice: no discovery, no standard states, no streaming contract.
- Same task three ways by hand: direct function call, plain REST POST, shared queue/file drop.

### L1 — Discover first: the Agent Card

- Server publishes `/.well-known/agent-card.json`: name, description, **URL**,
  supported skills (id, description, examples), capabilities (streaming? push notifications?),
  auth schemes, protocol version. Print the full card `[client] discovered agent: …`.
- Client fetches the card **before** any task. No card = no standard way in. Show that failure once.

### L2 — Behind the scenes: the Task lifecycle (the core to internalise)

| Step | What travels | Printed as |
|---|---|---|
| Client sends `message/send` | Message: role, Part(s) — text / file / structured data, contextId, taskId (optional) | `[client] send …` `[server] received …` |
| Server creates Task | Task with id + state `submitted` → `working` | `[server] task created, state=submitted` |
| Server streams or responds | status updates, `input-required`, artifacts (outputs), final state `completed` / `failed` / `canceled` | `[server] state=… artifact=…` |
| Client polls `tasks/get` | same Task object, current state | `[client] poll → state=…` |

- When each method is called: `message/send` (start), `message/stream` (live updates over SSE),
  `tasks/get` (poll / reconnect), `tasks/cancel`, `tasks/resubscribe` (reattach to a stream),
  push-notification config set/get (webhook callback URL for long tasks).
- Two `.py` classes like MCP: `A2A/a2a_server.py` (agent executor class) + `A2A/a2a_client.py`, notebook drives both.
- `input-required` state = the remote agent asking *you* a question mid-task —
  directly compared with `LLM_Ask_Question/` and MCP elicitation.

### L3 — Multiple ways, same two agents

| Way | Shape | When |
|---|---|---|
| Direct function call | In-process, by hand | Same codebase only |
| Plain REST (FastAPI, no A2A) | Your own endpoints/payloads | Full control, no interop |
| MCP tool call to Agent B | B wrapped as a "tool" server | Quick hack; hides task state |
| **A2A over JSON-RPC/HTTP** | Card discovery + Task lifecycle + SSE streaming | Standard agent-to-agent case |
| A2A with push notifications | Webhook callback, no polling | Long-running tasks |

Also: one agent **delegating a sub-task** to a second agent (planner → specialist), traced end to end.

### L4 — Advanced A2A

- **Parts and artifacts:** text vs file vs data parts; artifacts as the durable output of a task.
- **Streaming vs polling vs push:** same task run all three ways; when each wins (latency, scale, NAT/firewalls).
- **Authentication:** API key / OAuth2 / OIDC bearer on HTTP — card advertises schemes, server enforces; `401` vs success printed both sides.
- **Multi-turn context:** `contextId` grouping messages into one conversation; task vs context distinction.
- **Transports/bindings:** primary JSON-RPC 2.0 over HTTP (with SSE for streaming); note the spec's additional gRPC and REST bindings — verify against the current spec at build time, implement JSON-RPC first.
- **Errors + cancellation:** failed state with error detail, client `tasks/cancel` mid-work, server-side timeout.
- **MCP vs A2A decision table** (final takeaway): agent→tool/data = MCP; agent→agent with its own opaque internals = A2A. Both in capstone.

### L5 — Break it, then fix it

- Agent server down at discovery; task never finishes (poll timeout); stream drops mid-task → `tasks/resubscribe` or `tasks/get` recovery; cancel a running task; malformed message part → validation error.
- Done when the notebook trace shows a clean delegated task plus each failure, labelled `[a2a] …`.

---

## Every other folder — same ladder, own content

Format for each: `L0 raw → L1 basic → L2 behind-scenes → L3 multiple ways → L4 advanced → L5 break/fix`, notebook + `.py` where lifecycle matters, prints labelled `[folder] …` at every step.

### `AI_Tool_calling/`
- L0: call a Python function directly from parsed text. L1: model tool calling (schema, `tool_choice`, parallel calls).
- L2: trace — prompt → model reply (tool-call JSON) → your code runs it → result back → final answer. Print all four payloads.
- L3: ways — manual JSON parsing vs SDK helper vs framework. Structured output vs tool calling: when each.
- L4: argument validation, tool errors fed back to model, streaming tool calls, many-tool selection problem.
- Artefact: notebook + `tools.py`. L5: model calls wrong tool / bad args → recover.

### `Agent_Loop/`
- L0: `while` loop calling model → action → observe, by hand (`.py` class `AgentLoop`, logged every turn).
- L1: loop with stop conditions, max steps, observation formatting.
- L2: turn lifecycle diagram; print `[agent] thought/action/observation` each turn; where loops hang or spin.
- L3: ways — raw loop vs ReAct-style prompt vs framework loop (preview of LangGraph). 
- L4: retries, step/memory limits, human-in-the-loop pause, cost/step guardrails.
- L5: loop that never ends / repeats same action → detection + fix.

### `Langchain/`
- L0: same task as plain Python, then as a LangChain chain — diff shown line by line.
- L1: prompt templates, chains, output parsers, simple memory.
- L2: behind scenes — runnable composition (`|`), callbacks: print each step's input/output via callbacks.
- L3: ways — chain vs agent vs plain code; LCEL vs older chains (know what changed and why).
- L4: streaming, async, error handling, when LangChain hides too much (the L0 comparison decides).
- Artefact: notebook + `.py` for the chain used later in RAG.

### `RAG/`
- L0: keyword search over text files by hand (`str.find` scoring) — feel why embeddings exist.
- L1: chunk → embed → store (FAISS/Chroma) → retrieve → prompt → answer with citations.
- L2: print chunk sizes, top-k scores, the exact context string sent to the model.
- L3: ways — embed-model choices, chunk strategies (fixed/sentence/semantic), vector stores compared.
- L4: hybrid search (BM25+vector), reranking, query rewriting, PDF/table ingestion, eval hook for `RAGAs/`.
- L5: retrieval miss / wrong chunk answered confidently → diagnose from prints, fix chunking or k.

### `LangGraph/`
- L0: the `Agent_Loop` while-loop redrawn as explicit state + steps by hand.
- L1: one graph: nodes, edges, shared state, conditional edge. `.py` class, state printed after every node.
- L2: behind scenes — super-step execution, checkpointing: print `[graph] node entered / state diff`.
- L3: ways — plain loop vs LangGraph vs LangChain agent, same task, compared.
- L4: cycles/loops done right, interrupt + human approval, persistence/resume, streaming events.
- L5: infinite cycle / bad state update → guard + fix. Reuse the MCP tool server here later.

### `Playwright/`
- L0: drive a browser with raw CDP-style calls / `requests` scraping — see what breaks (JS pages).
- L1: open page, click, fill, assert, screenshot. `.py` script, print each action.
- L2: locators behind scenes: DOM snapshot print, why one selector is stable and another is not.
- L3: ways — sync vs async API, headed vs headless, record/generate-script mode.
- L4: waits done right (no sleeps), network interception, storage/auth state reuse, flake diagnosis.
- L5: site changes / element missing → resilient locator fix. Feeds `ComputerUse/`.

### `ComputerUse/`
- L0: scripted Playwright steps (from previous folder) — no model involved.
- L1: screenshot → model decides click/type → act → repeat. `.py` class, print `[cu] see/decide/act`.
- L2: the loop anatomy: observation size, action space, grounding (coordinates vs element refs).
- L3: ways — coordinate-based vs DOM/element-based vs hybrid. Screenshot-only vs accessibility-tree.
- L4: safety rails (allow-listed actions/sites), step limits, undo/verify-after-act, cost control.
- L5: model clicks wrong thing → verify step catches it → fix prompt/guard. Never run unguarded.

### `ML/`
- L0: linear regression by hand (numpy) on a small dataset — print loss per epoch.
- L1: scikit-learn pipeline: split → train → predict → metrics. Notebook-friendly, plots.
- L2: behind scenes — what `fit` stores, train/test leakage shown deliberately once.
- L3: ways — hand numpy vs sklearn vs (only if time) a tiny neural net. When ML beats an LLM call and vice versa.
- L4: features, imbalance, cross-validation, pipeline leakage traps, model persistence.
- L5: overfit on purpose → diagnose from curves → fix. Purpose: the non-LLM baseline for all other folders.
let's try all algos i.e. random forst , to nearest neighbour, gradient decent , support vector machine.

### `GraphDB/` — rich (this folder goes deep, LadybugDB)

Graph thinking first, database second.

- **L0 — Graph by hand, no DB:** nodes/edges as Python dicts + adjacency lists.
  BFS/DFS traversal written by hand, printed step by step. Shortest path by hand (BFS).
  Real dataset: a small movie/person or docs/concepts graph, loaded from CSV.
- **L1 — LadybugDB basics:** use LadybugDB embedded (pip `ladybug`, local file DB — no server/Docker needed; verify package name at build time, fallback: NetworkX), create nodes/relationships
  with properties, `MERGE` vs `CREATE` (idempotent loading — run twice, no duplicates, prove it),
  basic Cypher: `MATCH`, `WHERE`, `RETURN`, patterns `(a)-[:KNOWS]->(b)`.
- **L2 — Behind the scenes:** print the Cypher sent and rows returned for every query.
  `EXPLAIN` vs `PROFILE`: read the query plan, spot `NodeByLabelScan` vs `NodeIndexScan`,
  cartesian product warnings. Traversal explained: how variable-length `*1..3` expands step by step.
- **L3 — Multiple ways, same questions:**
  Cypher vs Python driver (sync + async) vs hand BFS on dicts vs NetworkX on the same data.
  Decision table: graph DB vs relational (SQL joins) vs document vs vector store —
  same query ("friends of friends", "cheapest path", "docs about X") attempted in the graph way,
  with the SQL-shaped pain shown once so the contrast is real.
- **L4 — Advanced / rich part:**
  - *Schema design:* labels, properties, relationship types; uniqueness constraints + indexes
    (node property index, full-text index, **vector index** inside LadybugDB); when an index changes the plan.
  - *Path queries:* `shortestPath`, `allShortestPaths`, bounded variable-length patterns,
    path predicates. Cost of unbounded `*` shown safely on the lab graph.
  - *Graph algorithms (GDS-style ideas, library or hand):* PageRank, connected components / community,
    node similarity — what each answers that Cypher alone does not.
  - *Aggregation + shaping:* `count`, grouping, collecting paths, returning trees/maps for an app.
  - *Transactions + driver craft:* explicit transactions, batched writes (`UNWIND`), connection pooling,
    local file lifecycle (open/close, checkpoint) instead of server auth/TLS, error kinds and retry-once behaviour.
  - *Graph for AI (bridge to `RAG/`):* build a small knowledge graph from text
    (entities + relations), entity-linked retrieval — find chunks via graph neighbourhood,
    hybrid query: Cypher traversal + vector similarity in one answer, each part printed.
- **L5 — Break it, then fix it:** exploding traversal (result blow-up), accidental cartesian product,
  duplicate nodes from `CREATE`, slow query with no index. Diagnose from `PROFILE`, fix with bounds,
  constraints, indexes. Done when `PROFILE` shows index scans where they should be.

### `RAGAs/`
- L0: judge answers by hand on 5 questions (score sheet in notebook) — what "good" means before automating.
- L1: RAGAS metrics on the `RAG/` module: faithfulness, answer relevancy, context precision/recall.
- L2: behind scenes — print the synthetic judge prompts RAGAS sends, and the scores returned.
- L3: ways — RAGAS vs hand scoring vs simple string-overlap metrics. When each lies.
- L4: building a golden dataset, comparing two RAG variants honestly (same set, same judge settings).
- L5: metric says good, human says bad (or reverse) → find why, fix the test set.

### `EVAL/`
- L0: hand-grade 10 outputs against a rubric. L1: test harness — cases, expected checks, pass/fail report.
- L2: behind scenes — print each case input, model output, checker verdict, and why.
- L3: ways — exact-match vs LLM-judge vs unit-test style asserts; offline eval vs live monitoring.
- L4: judge bias/variance, regression suites, CI-style eval gate, cost of eval itself.
- Artefact: reusable `eval_harness.py` reused by `RAGAs/` and capstone. L5: flaky judge → stabilise (temp, rubric, repeats).

### `Prompt_Injection/`
- L0: naive RAG/agent trust — paste a malicious instruction into a doc, watch it obey.
- L1: attack taxonomy on your own folders: direct injection, indirect (in retrieved docs), tool-output injection.
- L2: behind scenes — print where the poisoned text enters context, label `[inj] payload in retrieved chunk`.
- L3: ways defence — none vs delimiters/instruction hierarchy vs allow-listed tools vs human approval. Compare honestly (none is airtight).
- L4: least-privilege tools, output validation, separating data vs instructions, logging attack attempts.
- L5: red-team your fixed version, report what still gets through. Never "solved", contained.

### `Git/` — detailed: what `.git` contains at every step

Everything below is done in a throwaway lab repo inside `Git/lab/` first,
with a snapshot helper that prints what changed under `.git/` after each command
(`ls -R .git/refs`, `git count-objects -v`, `git ls-files -s`, `git cat-file -p …`).

**The `.git/` anatomy (learn once, refer back):**

| Path | What it is |
|---|---|
| `objects/` | All content, addressed by SHA. Fan-out dirs by first 2 hex chars. Loose objects → later packed into `objects/pack/` (packfiles + `.idx`). |
| `refs/heads/`, `refs/tags/` | One small file per branch/tag = just a SHA pointer. |
| `HEAD` | Symbolic ref: usually `ref: refs/heads/main` — "which branch you are on". Detached HEAD = SHA directly. |
| `index` | Binary staging area: file paths + blob SHAs + stat cache. This is what `git add` writes. |
| `config` | Repo config: remotes, upstream branch, user. |
| `logs/` (reflog) | Journal of every HEAD/ref move. Your recovery net. |
| `refs/remotes/origin/…` | Remote-tracking refs, updated by `fetch`/`push`, never edited by hand. |

**Object types — the only 4 things Git stores:**

- **blob** — one file's exact bytes. No filename inside.
- **tree** — one directory: names → blob/tree SHAs. Trees nest, mirroring your folder tree. This is the "tree" concept.
- **commit** — tree SHA + parent commit SHA(s) + author/committer + message.
- **tag object** — optional annotated label pointing at a commit.

**What each command does inside `.git` (print each one):**

- `git add f.py` → hashes `f.py` → new **blob** under `objects/xx/…`, and a row in **`index`** (path, SHA, mode).
  Nothing is committed yet. Show: `git ls-files -s`, `git hash-object f.py`.
- `git commit` → builds **tree objects** from the index (nested, one per folder), then a **commit object**
  (tree + parent = previous HEAD + message), moves `refs/heads/<branch>` to the new SHA, appends reflog.
  Show: `git cat-file -p HEAD`, `git cat-file -p HEAD^{tree}`, `git ls-tree -r HEAD`.
- `git branch x` → creates one file `refs/heads/x` with current SHA. Branches are nearly free — no copy of files.
- `git checkout/switch x` → rewrites working files from x's tree, updates `index` and `HEAD`.
- `git push origin main` → negotiates with remote, sends missing objects as one **packfile**,
  updates remote ref, updates local `refs/remotes/origin/main`. Show `git push -v`, `git ls-remote`.
  Non-fast-forward = remote moved first → push rejected, by design.
- `git pull` = `fetch` (update remote-tracking refs + objects) then `merge`/`rebase`.

**Worktree — the tree concept: test code without disturbing your working copy:**

- `git worktree add ../test-wt feature-x` → second working folder sharing the same `objects/` and refs,
  but its own `index`/`HEAD` (stored under `.git/worktrees/test-wt/`). Use it to: run the test suite
  on a branch, try a risky change, or review someone's branch — main folder untouched.
  Remove with `git worktree remove ../test-wt`.
- Supporting idea: tree objects are the snapshot structure (`git ls-tree -r` prints the repo as a tree of SHAs),
  and a worktree checks out one such tree into its own folder. Worktree is the tool; tree objects explain what it checks out.
- Lab flow: branch → worktree → edit + run tests there → merge branch → remove worktree. Print `.git/worktrees/` before/after.

**Branch → merge, both kinds:**

- Fast-forward: branch tip is ahead of main, main just moves to it. No new commit.
- True merge: diverged → new **merge commit with 2 parents**. Conflict = both edited same lines:
  conflict markers in file, resolve, `git add`, commit. Or `git merge --abort` to bail cleanly.
- Rebase vs merge shown on the same lab history, with the rewritten-SHA warning (never rebase pushed/shared history).

**Make a mess, then recover (scripted lab, each labelled):**

1. Commit a secret `.env` by mistake → `git rm --cached`, fix `.gitignore`, rewrite with `commit --amend`
   (local only) — and why pushed history needs a different fix.
2. Delete the wrong branch / lose a commit → find SHA in reflog (`git reflog`), restore branch to it.
3. Bad merge in progress → `merge --abort`; conflict you half-fixed → resolve from scratch.
4. Detached HEAD commit → rescue by branching at that SHA before switching away.
5. Stash mess: stash, pop conflict, recover original stash entry. `reset --soft/--mixed/--hard` compared,
   `--hard` only ever in the lab.
6. Undo ladder taught explicitly: `restore` (working file) → `reset` (index/branch, local) →
   `revert` (new inverse commit, safe for pushed history).

**Command → `.git` change → inspect with:**

| Command | Changes | Inspect by |
|---|---|---|
| `add` | new blob + `index` row | `ls-files -s` |
| `commit` | trees + commit object, branch ref, reflog | `cat-file -p HEAD` |
| `branch` | one ref file | `ls .git/refs/heads` |
| `merge` | merge commit (2 parents) or ref fast-forward | `log --graph` |
| `push` | packfile sent, remote + tracking refs | `push -v`, `ls-remote` |
| `worktree add` | `.git/worktrees/<name>/` (own index/HEAD) | `git worktree list` |

**Ways compared (L3):** merge vs rebase, stash vs wip-commit vs worktree,
`reset` vs `revert`, squash vs keep history. Repo rule: commit per module level,
`.gitignore` for `.venv`/`.env` from day one, tag per finished folder.
GitHub assumed: create the remote repo at scaffold time, set `origin`,
push `main` after each finished level, worktree-testing happens on local branches before push.

### `LLM_Ask_Question/` — teach the LLM to ask back instead of assuming

Most systems rush to an answer. Often the right move is one good question:
info is missing, ambiguous, or two readings lead to very different work.
Coding platforms do this well — explore first, ask only what cannot be found.

- **L0 — By hand, no model:** a task function with explicit slot checks
  (`if not goal: ask(...)`). Shows the shape: collect slots → check → ask or proceed.
- **L1 — Model-assisted:** before answering, the model lists what it does not know
  and drafts its clarifying question. Print `[llm] unknown: … / question: …`.
- **L2 — Behind the scenes:** the decision flow as a diagram + trace:
  parse request → extract known slots → mark missing/ambiguous → *ask vs proceed* decision
  → fold the answer back in → proceed. Print the slot table at every step.
- **L3 — Multiple ways to ask:**
  rule-based slot checks vs model-generated question vs structured options
  (2–3 choices + a recommended default, like a question tool) vs a short form
  (several fields at once, cf. MCP elicitation in `MCP/`). Compare annoyance vs safety.
- **L4 — Advanced judgement, the real subject:**
  - *Ask vs assume matrix:* cost of a wrong assumption vs cost of interrupting.
    Reversible + cheap → assume and disclose ("assuming X, tell me if wrong"). Expensive/irreversible → ask.
  - *One question per round*, max rounds; bundle only independent questions.
  - *Explore before asking* (the coding-platform trick): read the repo/files/context first,
    ask only what the environment cannot answer. Demo on an ambiguous coding task: "fix the login" —
    find the login code, then ask the one thing that is genuinely unknown.
  - *Question quality:* specific, offers options, says why it matters, accepts "just pick".
  - *State:* slots + answers persist across rounds; user can change an earlier answer.
- **L5 — Break it both ways:** (a) never-ask mode confidently builds the wrong thing;
  (b) ask-about-everything mode interrogates forever. Fix: question budget + ask/assume matrix.
  Artefact: `.py` class `ClarifyLoop` + notebook; reused in capstone and `Agent_Harness/`.

### `Agent_Harness/` — the scaffold that runs an agent safely and repeatably

A harness is everything around the agent loop: runner, tools, permissions,
limits, logging, checkpoints. The model proposes; the harness decides what is allowed to happen.

- **L0 — Raw loop, no harness:** reuse `Agent_Loop/` as-is. It can loop forever, run any tool,
  spend anything, and leaves no trace. Print the risks as they happen.
- **L1 — Minimal harness (`.py` class `AgentHarness`):** wrap the loop with
  max steps, max cost/tokens, tool allow-list, and a step log. Print `[harness] step n: allowed/blocked …`.
- **L2 — Behind the scenes:** per-step pipeline diagram —
  model proposes action → harness checks permission/budget → (optional human approval) →
  tool runs in sandbox → result validated → logged → next step. Every hook prints.
- **L3 — Multiple ways:** hand-rolled harness vs LangGraph runtime (checkpoints/interrupts)
  vs framework harness; and the coding-agent harness shape (file tools + sandboxed shell +
  diff review before accepting changes). Same task in each, compared.
- **L4 — Advanced harness parts:**
  - *Permissions:* allow / ask-first / deny per tool; path allow-lists for file access.
  - *Sandbox:* shell + filesystem isolation, network off by default, secrets kept out of prompts.
  - *Budgets + brakes:* step/token/cost caps, timeouts, kill switch, loop/repeat detection.
  - *Checkpoints + resume:* save state each step, resume after crash or approval.
  - *Observability:* structured step log (prompt, action, result, cost) — the same trace `EVAL/` scores.
  - *Hooks:* before/after tool hooks for validation, redaction, injection checks (links `Prompt_Injection/`).
  - Naming clarity: *agent harness* runs the agent; *eval harness* (`EVAL/`) tests it. Different jobs.
- **L5 — Break it inside the harness:** runaway loop, forbidden tool call, budget blow-out —
  harness stops each one and logs why. Tune one permission too tight (task now impossible) and fix it.
  Artefact: `agent_harness.py`, reused by the capstone.

### `GPS_and_Maps/` — basics only, deliberately not advanced

Understand location data and maps well enough to plot, measure, and sanity-check. No deep GIS.

- **L0 — By hand:** latitude/longitude as numbers; distance between two points by hand
  (haversine formula in a few lines, printed). Degrees vs metres intuition.
- **L1 — Plot a track:** load a `.gpx`/CSV track (synthetic sample generated in-code if no real file),
  plot points in order on a map in the notebook (folium or plotly). Print point count, time span.
- **L2 — Behind the scenes, light:** what a GPS fix contains (lat, lon, timestamp, accuracy);
  why points jump (noise); how web maps work in one idea — tiles fetched/resized by zoom level.
  Printed, not belaboured.
- **L3 — Multiple ways to show/measure:** folium map vs plotly scatter vs distance table;
  online tiles vs offline points-only plot. When you need a real map at all.
- **L4 — Just a little more:** speed and elevation change from a track, smoothing one noisy jump,
  simple "entered/left an area" check (distance to a centre point). Stops there on purpose.
- **L5 — Break the naive version:** one wild outlier point ruins total distance → filter it, show before/after.
  Explicit non-goals: projections, routing engines, GIS layers, spatial DBs.

### Capstone (after all folders, in root or `capstone/`)

RAG over GraphDB-linked docs → MCP tool server (stdio + HTTP) → planner agent delegates via A2A to a specialist → LangGraph agent inside `Agent_Harness` (permissions, budgets), asking via `LLM_Ask_Question` when stuck → Playwright/ComputerUse action → RAGAs-evaluated, injection-tested, Git-tagged. Optional small GPS track plot as the "real data" flavour. Every log line labelled; one full trace saved as evidence.

## Build order

1. Scaffold: `.venv` (brew `python@3.12`), root `requirements.txt`, `.gitignore`, root README progress table, folder template copied from the ladder above, `shared/llm_provider.py` (model-agnostic, default `muse-ember-1.1`, central `LLM_STUB` switch default off — verify the real endpoint/key here), empty root `STUCK.md` for the stuck rule, GitHub remote + first push.
2. `AI_Tool_calling/` → `Agent_Loop/` → `MCP/` (gold standard, sets the bar) → `A2A/`.
3. `Langchain/` → `RAG/` → `LangGraph/` → `LLM_Ask_Question/` → `Agent_Harness/`.
4. `Playwright/` → `ComputerUse/`.
5. `ML/` → `LadybugDB_or_graphDB/` (rich) → `GPS_and_Maps/` (light, slot in any time).
6. `RAGAs/` → `EVAL/` → `Prompt_Injection/`. `Git/` woven through from step 1, lab before real history matters.
7. Capstone. Each folder done only when its L5 checklist passes.

## Validation (per folder, no exceptions)

- Fresh venv run: `pip install -r requirements.txt` in that folder, then run notebook top-to-bottom / `.py` main. No error, every `[label]` trace present.
- Real output only: a run with `LLM_STUB=on` (or any `[stub]` line) does not count as passing. Blocked items go to `STUCK.md`, not into fake results.
- L5 break-it cells run and show the labelled failure + fix.
- README "when NOT to use it" section exists — if you cannot name a downside, the level is not done.

## Open questions — still pending (all others resolved)

Resolved: Python via Homebrew (`python@3.12` for `.venv`), LadybugDB embedded instead of
Neo4j, GitHub assumed from the start, folder renamed to `Playwright/`, Git tree concept =
`git worktree`, MCP detail lives in `MCP/README.md` only, model provider central and
model-agnostic in `shared/llm_provider.py` with default model `muse-ember-1.1`.

1. **Depth tiers:** Deep = MCP, A2A, RAG, LangGraph, AI_Tool_calling; Light = GPS_and_Maps only;
   everything else Standard. Confirm, or move a folder up/down a tier.
2. **`muse-ember-1.1` endpoint:** assumed callable from the local venv with `MODEL_BASE_URL` + key
   in `.env`. To verify at scaffold time — if it is not directly callable, log it in `STUCK.md`
   and move on (stub stays off unless deliberately switched on centrally). No folder code changes either way.

Defaults stand until you answer — say `go` to start with the scaffold (step 1) or correct any item above.
