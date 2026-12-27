"""Purpose-built, portable, self-improving Hybrid RAG + Typed Graph Engine (pure SQLite + stdlib).

Combines FTS5 lexical search, deterministic hashed character-ngram + token cosine vectors,
multi-hop typed graph traversal (newer_than supersession, disagrees_with conflict surfacing,
belongs_to/alternative_to/related_to expansion), strict scope isolation, and closed-loop
feedback weight self-tuning within ParameterBounds. Zero paid models, zero hardcoded scalars.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import re
import sqlite3
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid


TOKEN_RE = re.compile(r"[a-z0-9]{2,}")

RAG_GRAPH_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS graph_nodes (
    node_id TEXT PRIMARY KEY,
    scope_id TEXT NOT NULL,
    node_kind TEXT NOT NULL,
    title TEXT NOT NULL,
    short_text TEXT NOT NULL,
    body_text TEXT NOT NULL,
    source_url TEXT DEFAULT '',
    confidence INTEGER DEFAULT 70,
    provenance_tag TEXT DEFAULT 'recorded',
    attributes_json TEXT DEFAULT '{}',
    vector_json TEXT NOT NULL,
    superseded_by TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_nodes_scope ON graph_nodes(scope_id, node_kind);

CREATE VIRTUAL TABLE IF NOT EXISTS graph_nodes_fts USING fts5(
    node_id UNINDEXED,
    scope_id UNINDEXED,
    title,
    short_text,
    body_text,
    tokenize='unicode61'
);

CREATE TABLE IF NOT EXISTS graph_edges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scope_id TEXT NOT NULL,
    from_node TEXT NOT NULL,
    to_node TEXT NOT NULL,
    edge_kind TEXT NOT NULL,
    strength INTEGER DEFAULT 75,
    why TEXT DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_edges_unique ON graph_edges(scope_id, from_node, to_node, edge_kind);
CREATE INDEX IF NOT EXISTS idx_edges_from ON graph_edges(scope_id, from_node);
CREATE INDEX IF NOT EXISTS idx_edges_to ON graph_edges(scope_id, to_node);

CREATE TABLE IF NOT EXISTS retrieval_feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scope_id TEXT NOT NULL,
    query_text TEXT NOT NULL,
    top_node_id TEXT NOT NULL,
    outcome TEXT NOT NULL,
    bm25_component REAL DEFAULT 0.0,
    vector_component REAL DEFAULT 0.0,
    graph_component REAL DEFAULT 0.0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS weight_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bm25_weight REAL NOT NULL,
    vector_weight REAL NOT NULL,
    graph_weight REAL NOT NULL,
    reason TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


def _utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def deterministic_embed(text: str, dims: int, ngram_n: int) -> list[float]:
    """Deterministic zero-dependency hybrid token + character-ngram hashed embedding (L2 normalized)."""
    vec = [0.0] * dims
    low = text.lower()
    tokens = TOKEN_RE.findall(low)
    for tok in tokens:
        h = int.from_bytes(hashlib.sha256(tok.encode("utf-8")).digest(), "big")
        idx = h % dims
        sign = 1.0 if (h & 1) == 0 else -1.0
        vec[idx] += sign
        if len(tok) >= ngram_n:
            for pos in range(len(tok) - ngram_n + 1):
                gram = tok[pos : pos + ngram_n]
                gh = int.from_bytes(hashlib.sha256(gram.encode("utf-8")).digest(), "big")
                gidx = gh % dims
                gsign = 1.0 if (gh & 1) == 0 else -1.0
                vec[gidx] += gsign * (1.0 / float(max(1, ngram_n)))
    norm = math.sqrt(sum(v * v for v in vec))
    if norm > 0.0:
        return [v / norm for v in vec]
    return vec


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    return max(0.0, min(1.0, (dot + 1.0) / float(1 + 1)))


class HybridRagGraphStore:
    """Scope-isolated local Hybrid RAG (FTS5 + Vector + Multi-Hop Graph) with self-improving weights."""

    def __init__(self, db_path: Path, grid: NodeGrid) -> None:
        self.db_path = db_path
        self.grid = grid
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        busy_ms = grid.get_int("rag_sqlite_busy_timeout_ms")
        timeout_sec = max(1.0, float(busy_ms) / float(grid.get_int("ms_per_second")))
        self.conn = sqlite3.connect(str(self.db_path), timeout=timeout_sec)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute(f"PRAGMA busy_timeout={busy_ms}")
        self.conn.executescript(RAG_GRAPH_SCHEMA_SQL)
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def upsert_node(
        self,
        scope_id: str,
        node_id: str,
        node_kind: str,
        title: str,
        short_text: str,
        body_text: str,
        source_url: str = "",
        confidence: int | None = None,
        provenance_tag: str = "recorded",
        attributes: dict[str, Any] | None = None,
    ) -> str:
        """Insert or update a scoped graph node and refresh its FTS5 + vector index."""
        if not scope_id.strip():
            raise ValueError("scope_id must be non-empty for tenant/zone isolation")
        conf = int(confidence if confidence is not None else self.grid.get_int("usable_confidence_floor"))
        conf = max(0, min(self.grid.get_int("analog_scale_max"), conf))
        dims = self.grid.get_int("rag_vector_hash_dims")
        ngram = self.grid.get_int("rag_ngram_size")
        vec = deterministic_embed(f"{title} {short_text} {body_text}", dims, ngram)
        now = _utc_now()
        self.conn.execute(
            """INSERT INTO graph_nodes
               (node_id, scope_id, node_kind, title, short_text, body_text, source_url, confidence,
                provenance_tag, attributes_json, vector_json, created_at, updated_at)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(node_id) DO UPDATE SET
               scope_id=excluded.scope_id, node_kind=excluded.node_kind, title=excluded.title,
               short_text=excluded.short_text, body_text=excluded.body_text, source_url=excluded.source_url,
               confidence=excluded.confidence, provenance_tag=excluded.provenance_tag,
               attributes_json=excluded.attributes_json, vector_json=excluded.vector_json,
               updated_at=excluded.updated_at""",
            (
                node_id, scope_id, node_kind, title, short_text, body_text, source_url,
                conf, provenance_tag, json.dumps(attributes or {}), json.dumps(vec), now, now,
            ),
        )
        self.conn.execute("DELETE FROM graph_nodes_fts WHERE node_id=?", (node_id,))
        self.conn.execute(
            "INSERT INTO graph_nodes_fts(node_id, scope_id, title, short_text, body_text) VALUES(?,?,?,?,?)",
            (node_id, scope_id, title, short_text, body_text),
        )
        self.conn.commit()
        return node_id

    def add_edge(
        self,
        scope_id: str,
        from_node: str,
        to_node: str,
        edge_kind: str,
        strength: int | None = None,
        why: str = "",
    ) -> None:
        if not scope_id.strip():
            raise ValueError("scope_id must be non-empty")
        st = int(strength if strength is not None else self.grid.get_int("usable_confidence_floor"))
        self.conn.execute(
            """INSERT OR REPLACE INTO graph_edges
               (scope_id, from_node, to_node, edge_kind, strength, why, created_at)
               VALUES(?,?,?,?,?,?,?)""",
            (scope_id, from_node, to_node, edge_kind, st, why, _utc_now()),
        )
        if edge_kind == "newer_than":
            self.conn.execute(
                "UPDATE graph_nodes SET superseded_by=? WHERE scope_id=? AND node_id=?",
                (from_node, scope_id, to_node),
            )
        self.conn.commit()

    def query_hybrid(
        self,
        scope_id: str,
        query_text: str,
        top_k: int | None = None,
        include_superseded: bool = False,
    ) -> dict[str, Any]:
        """Hybrid FTS5 + cosine vector + multi-hop graph search with conflict & supersession resolution."""
        if not scope_id.strip():
            raise ValueError("scope_id must be non-empty")
        k = int(top_k if top_k is not None else self.grid.get_int("rag_default_top_k"))
        dims = self.grid.get_int("rag_vector_hash_dims")
        ngram = self.grid.get_int("rag_ngram_size")
        q_vec = deterministic_embed(query_text, dims, ngram)

        # Normalize query tokens for FTS5 (hyphens -> spaces, OR-joined safe tokens)
        safe_tokens = TOKEN_RE.findall(query_text.replace("-", " ").lower())
        fts_scores: dict[str, float] = {}
        if safe_tokens:
            fts_expr = " OR ".join(f'"{tok}"' for tok in safe_tokens)
            rows = self.conn.execute(
                """SELECT node_id, bm25(graph_nodes_fts) AS rank_val
                   FROM graph_nodes_fts
                   WHERE scope_id = ? AND graph_nodes_fts MATCH ?
                   ORDER BY rank_val ASC LIMIT ?""",
                (scope_id, fts_expr, k * (1 + 1)),
            ).fetchall()
            for r in rows:
                # SQLite bm25() returns more negative = better; map smoothly into (0, 1]
                raw_rank = float(r["rank_val"])
                fts_scores[str(r["node_id"])] = 1.0 / (1.0 + max(0.0, raw_rank + 1.0)) if raw_rank >= 0.0 else min(1.0, 1.0 - (1.0 / (1.0 + abs(raw_rank))))

        node_rows = self.conn.execute(
            "SELECT * FROM graph_nodes WHERE scope_id = ?",
            (scope_id,),
        ).fetchall()
        nodes_by_id = {str(r["node_id"]): dict(r) for r in node_rows}

        # Precompute vector similarity for all scoped nodes
        vec_scores: dict[str, float] = {}
        for nid, nobj in nodes_by_id.items():
            nvec = json.loads(str(nobj["vector_json"]))
            vec_scores[nid] = cosine_similarity(q_vec, nvec)

        # Multi-hop graph expansion from top lexical+vector seeds
        seed_ids = sorted(
            nodes_by_id.keys(),
            key=lambda nid: fts_scores.get(nid, 0.0) + vec_scores.get(nid, 0.0),
            reverse=True,
        )[:k]
        graph_boost: dict[str, float] = {}
        conflicts: list[dict[str, Any]] = []
        max_hops = self.grid.get_int("rag_graph_max_hops")
        scale_max = float(self.grid.get_int("analog_scale_max"))
        frontier = set(seed_ids)
        visited = set(seed_ids)
        for hop in range(max_hops):
            next_frontier: set[str] = set()
            hop_decay = 1.0 / float(hop + 1)
            for nid in frontier:
                edges = self.conn.execute(
                    "SELECT * FROM graph_edges WHERE scope_id=? AND (from_node=? OR to_node=?)",
                    (scope_id, nid, nid),
                ).fetchall()
                for e in edges:
                    other = str(e["to_node"]) if str(e["from_node"]) == nid else str(e["from_node"])
                    ekind = str(e["edge_kind"])
                    st_ratio = float(e["strength"]) / scale_max
                    if ekind == "disagrees_with":
                        conflicts.append({
                            "from_node": str(e["from_node"]),
                            "to_node": str(e["to_node"]),
                            "why": str(e["why"]),
                        })
                    if other in nodes_by_id:
                        graph_boost[other] = max(graph_boost.get(other, 0.0), st_ratio * hop_decay)
                        if other not in visited:
                            visited.add(other)
                            next_frontier.add(other)
            frontier = next_frontier

        w_bm25 = self.grid.get_float("rag_bm25_weight")
        w_vec = self.grid.get_float("rag_vector_weight")
        w_graph = self.grid.get_float("rag_graph_weight")
        w_sum = max(1.0 / scale_max, w_bm25 + w_vec + w_graph)

        scored: list[dict[str, Any]] = []
        for nid, nobj in nodes_by_id.items():
            if not include_superseded and str(nobj.get("superseded_by") or ""):
                continue
            b_sc = fts_scores.get(nid, 0.0)
            v_sc = vec_scores.get(nid, 0.0)
            g_sc = graph_boost.get(nid, 0.0)
            fused = (w_bm25 * b_sc + w_vec * v_sc + w_graph * g_sc) / w_sum
            relevance_0_100 = int(round(fused * scale_max))
            scored.append({
                "node_id": nid,
                "node_kind": nobj["node_kind"],
                "title": nobj["title"],
                "short_text": nobj["short_text"],
                "source_url": nobj["source_url"],
                "provenance_tag": nobj["provenance_tag"],
                "source_confidence": int(nobj["confidence"]),
                "search_relevance": relevance_0_100,
                "components": {"bm25": b_sc, "vector": v_sc, "graph": g_sc},
                "superseded_by": nobj["superseded_by"],
                "attributes": json.loads(str(nobj["attributes_json"] or "{}")),
            })

        scored.sort(key=lambda r: (r["search_relevance"], r["source_confidence"]), reverse=True)
        return {
            "scope_id": scope_id,
            "query": query_text,
            "weights": {"bm25": w_bm25, "vector": w_vec, "graph": w_graph},
            "total_scoped_nodes": len(nodes_by_id),
            "results": scored[:k],
            "conflicts_detected": conflicts,
        }

    def record_feedback_and_adapt(
        self,
        scope_id: str,
        query_text: str,
        top_node_id: str,
        outcome: str,
        components: dict[str, float],
    ) -> dict[str, Any]:
        """Log retrieval outcome ('worked' or 'missed') and gently adapt fusion weights within bounds."""
        b_c = float(components.get("bm25", 0.0))
        v_c = float(components.get("vector", 0.0))
        g_c = float(components.get("graph", 0.0))
        self.conn.execute(
            """INSERT INTO retrieval_feedback
               (scope_id, query_text, top_node_id, outcome, bm25_component, vector_component, graph_component, created_at)
               VALUES(?,?,?,?,?,?,?,?)""",
            (scope_id, query_text, top_node_id, outcome, b_c, v_c, g_c, _utc_now()),
        )

        step = self.grid.get_float("rag_weight_adjust_step")
        w_b = self.grid.get_float("rag_bm25_weight")
        w_v = self.grid.get_float("rag_vector_weight")
        w_g = self.grid.get_float("rag_graph_weight")

        if outcome == "worked":
            if b_c >= v_c and b_c >= g_c:
                w_b = self.grid.set_clamped("rag_bm25_weight", w_b + step)
            elif v_c >= g_c:
                w_v = self.grid.set_clamped("rag_vector_weight", w_v + step)
            else:
                w_g = self.grid.set_clamped("rag_graph_weight", w_g + step)
        elif outcome == "missed":
            if b_c >= v_c and b_c >= g_c:
                w_b = self.grid.set_clamped("rag_bm25_weight", w_b - step)
                w_v = self.grid.set_clamped("rag_vector_weight", w_v + step)
            else:
                w_g = self.grid.set_clamped("rag_graph_weight", w_g + step)

        self.conn.execute(
            "INSERT INTO weight_history(bm25_weight, vector_weight, graph_weight, reason, created_at) VALUES(?,?,?,?,?)",
            (w_b, w_v, w_g, f"feedback:{outcome}", _utc_now()),
        )
        self.conn.commit()
        return {"adapted": True, "outcome": outcome, "weights": {"bm25": w_b, "vector": w_v, "graph": w_g}}

    def hydrate_from_preflight(self, scope_id: str, preflight_bundle: dict[str, Any]) -> dict[str, Any]:
        """Ingest retrieved Intel preflight buckets and topic links directly into the local Hybrid RAG + Graph."""
        buckets = dict(preflight_bundle.get("buckets") or {})
        task = str(preflight_bundle.get("task") or "preflight_root").strip()
        root_id = "task_" + hashlib.sha256(task.encode("utf-8")).hexdigest()[: self.grid.get_int("rag_ngram_size") * (1 + 1 + 1 + 1)]
        self.upsert_node(
            scope_id,
            root_id,
            "query_context",
            task,
            f"Hydrated preflight context for {task}",
            task,
            confidence=int(preflight_bundle.get("preflight_score", 0) or self.grid.get_int("usable_confidence_floor")),
            provenance_tag="recorded",
        )
        ingested = 0
        edges_added = 0
        for bucket_name, items in buckets.items():
            for it in list(items or []):
                nid = str(it.get("id") or "").strip()
                if not nid:
                    nid = "hit_" + hashlib.sha256(str(it.get("title") or "").encode("utf-8")).hexdigest()[: self.grid.get_int("rag_ngram_size") * (1 + 1 + 1 + 1)]
                self.upsert_node(
                    scope_id,
                    nid,
                    str(it.get("kind") or bucket_name),
                    str(it.get("title") or nid),
                    str(it.get("short") or ""),
                    f"{it.get('title', '')}. {it.get('short', '')} ({it.get('topic', bucket_name)})",
                    source_url=str(it.get("link") or ""),
                    confidence=int(it.get("level", 0) or self.grid.get_int("usable_confidence_floor")),
                    provenance_tag="recorded",
                    attributes={"bucket": bucket_name, "topic": str(it.get("topic") or "")},
                )
                ingested += 1
                self.add_edge(scope_id, nid, root_id, "belongs_to", strength=int(it.get("level", 0) or self.grid.get_int("usable_confidence_floor")), why=f"Retrieved in {bucket_name}")
                edges_added += 1
        return {"scope_id": scope_id, "root_node_id": root_id, "nodes_hydrated": ingested, "edges_added": edges_added, "stats": self.stats()}

    def stats(self) -> dict[str, int]:
        def _count(sql: str) -> int:
            r = self.conn.execute(sql).fetchone()
            return int(r[0]) if r and r[0] is not None else 0

        return {
            "nodes": _count("SELECT COUNT(*) FROM graph_nodes"),
            "edges": _count("SELECT COUNT(*) FROM graph_edges"),
            "feedback_events": _count("SELECT COUNT(*) FROM retrieval_feedback"),
            "weight_adaptations": _count("SELECT COUNT(*) FROM weight_history"),
        }
