# GraphDB — graphs with LadybugDB (rich folder)

**Plain words:** data as nodes and relationships; queries traverse connections
("friends of friends", "shortest path") instead of joining tables.

**Behind the scenes:** Cypher patterns like `(a)-[:KNOWS*1..2]->(c)` expand step by step —
the printed query and rows in `graph_db.py` show exactly what expanded. A hand-written
BFS (L0) shows the same traversal with no database at all.

**When NOT to use it:** flat records with simple filters (relational/document store),
or pure similarity search (vector store). Graph pays off when the *connections* are the question.

## Files

| File | What |
|---|---|
| `graph_db.py` | L0 hand BFS → L3 NetworkX compare (shortest path, PageRank) → L1 LadybugDB embedded: Cypher schema, MERGE loads, traversals |
| `01_graphdb.ipynb` | Notebook drives all three ways on the same 7-edge graph |

LadybugDB: embedded, local file, `pip install ladybug` — no server/Docker (Neo4j dropped by design).
State lives in `ladybug_data/` (git-ignored; delete to reset).

## Ladder (rich)

L0 graph by hand → L1 LadybugDB schema/Cypher → L2 printed queries+plans → L3 three ways +
graph-vs-relational-vs-vector decision table → L4 constraints/indexes where supported,
path queries, PageRank/community ideas, transactions, hybrid graph+vector retrieval bridge to `../RAG/` →
L5 exploding traversal (`*1..`) bounded and diagnosed from printed rows.

Run: `.venv/bin/python GraphDB/graph_db.py`
