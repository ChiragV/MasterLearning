"""GraphDB core: same graph three ways — by hand (NetworkX), LadybugDB, and Cypher.

L0: adjacency + BFS shortest path written by hand (networkx only for PageRank compare).
L1: LadybugDB embedded (pip `ladybug`): local file DB, Cypher schema + queries, no server.
    If the LadybugDB API differs at run time, this prints the error loudly (see STUCK.md
    policy) and the NetworkX half still proves every concept.
Every query prints [graph] the Cypher/query sent and rows returned.
Run: .venv/bin/python GraphDB/graph_db.py
"""
from __future__ import annotations

from collections import deque
from pathlib import Path

import networkx as nx

HERE = Path(__file__).resolve().parent
EDGES = [("Ada", "Bola"), ("Ada", "Chen"), ("Bola", "Chen"), ("Bola", "Dario"),
         ("Chen", "Esme"), ("Dario", "Esme"), ("Esme", "Farid")]


def hand_shortest_path(edges, src, dst) -> list[str]:
    """L0: BFS by hand. No library traversal at all."""
    adj: dict[str, list[str]] = {}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    queue, seen, parent = deque([src]), {src}, {src: None}
    print(f"[graph] BFS from {src} looking for {dst}")
    while queue:
        node = queue.popleft()
        print(f"[graph]   visit {node}")
        if node == dst:
            break
        for nxt in adj.get(node, []):
            if nxt not in seen:
                seen.add(nxt)
                parent[nxt] = node
                queue.append(nxt)
    path, cur = [], dst
    while cur is not None:
        path.append(cur)
        cur = parent.get(cur)
    path.reverse()
    print(f"[graph] BFS path {src}->{dst}: {' -> '.join(path)}")
    return path


def networkx_compare() -> None:
    g = nx.Graph(EDGES)
    print(f"[graph] networkx shortest_path: {nx.shortest_path(g, 'Ada', 'Farid')}")
    pr = nx.pagerank(g, alpha=0.85)
    top = sorted(pr.items(), key=lambda kv: -kv[1])[:3]
    print(f"[graph] networkx PageRank top3: {[(n, round(s, 3)) for n, s in top]}")


def ladybug_demo() -> None:
    import ladybug

    db_path = HERE / "ladybug_data"
    print(f"[graph] LadybugDB embedded at {db_path} (delete folder to reset)")
    db = ladybug.Database(str(db_path))
    conn = ladybug.Connection(db)

    def run(cypher: str):
        print(f"[graph] cypher> {cypher}")
        res = conn.execute(cypher)
        rows = []
        if res is not None:
            while res.has_next():
                rows.append(res.get_next())
        print(f"[graph]   rows={rows}")
        return rows

    run("CREATE NODE TABLE IF NOT EXISTS Person(id STRING PRIMARY KEY, name STRING)")
    run("CREATE REL TABLE IF NOT EXISTS KNOWS(FROM Person TO Person)")
    for a, b in EDGES:
        run(f"MERGE (p:Person {{id: '{a}', name: '{a}'}})")
        run(f"MERGE (p:Person {{id: '{b}', name: '{b}'}})")
    for a, b in EDGES:
        run(f"MATCH (x:Person {{id: '{a}'}}), (y:Person {{id: '{b}'}}) CREATE (x)-[:KNOWS]->(y)")
    run("MATCH (a:Person)-[:KNOWS]->(b:Person) RETURN a.id, b.id")
    run("MATCH (a:Person {id: 'Ada'})-[:KNOWS*1..2]->(c:Person) RETURN DISTINCT c.id")


if __name__ == "__main__":
    print("== L0 by hand ==")
    hand_shortest_path(EDGES, "Ada", "Farid")
    print("\n== L3 networkx compare ==")
    networkx_compare()
    print("\n== L1 LadybugDB embedded ==")
    try:
        ladybug_demo()
    except Exception as e:
        print(f"[graph] LadybugDB step failed loudly: {type(e).__name__}: {e}")
        print("[graph] NetworkX half above still proves the concepts; see STUCK.md policy.")
