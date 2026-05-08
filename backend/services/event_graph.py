"""
Event relationship graph builder.

Two modes (automatically selected):
1. SEMANTIC (if sentence-transformers installed):
   - Embeds each event title + summary → 384-dim vector
   - Computes pairwise cosine similarity
   - Draws arc if similarity > SEMANTIC_THRESHOLD
   - Arc strength = cosine similarity
   - Relationship type: "semantic" (data-driven) vs "causal" (strong sim)

2. RULE-BASED fallback (always available):
   - Static category affinity matrix
   - Regional connectivity weights
   - Same interface, weaker accuracy
"""

from __future__ import annotations
import uuid
from typing import List, Dict, Any

from services.embedder import embed_batch, cosine_similarity, is_available as embedder_available

SEMANTIC_THRESHOLD = 0.35   # arcs drawn above this cosine similarity
CAUSAL_THRESHOLD   = 0.55   # labelled "causal" above this (strong semantic overlap)
MAX_ARCS           = 60     # cap to avoid GPU/render overload

# ── Fallback affinity matrix ───────────────────────────────────────────────────
CATEGORY_AFFINITY = {
    ("monetary_policy", "inflation"):       0.9,
    ("monetary_policy", "markets"):         0.8,
    ("monetary_policy", "trade"):           0.6,
    ("monetary_policy", "monetary_policy"): 0.7,
    ("energy",          "inflation"):       0.85,
    ("energy",          "geopolitical"):    0.8,
    ("energy",          "trade"):           0.6,
    ("geopolitical",    "trade"):           0.75,
    ("geopolitical",    "markets"):         0.7,
    ("trade",           "markets"):         0.7,
    ("inflation",       "markets"):         0.75,
}

HIGH_CONNECTIVITY_PAIRS = {
    frozenset(["North America", "Europe"]),
    frozenset(["North America", "Asia"]),
    frozenset(["Europe",        "Asia"]),
    frozenset(["Middle East",   "Europe"]),
    frozenset(["Middle East",   "Asia"]),
}


def build_arcs(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if embedder_available() and len(events) >= 2:
        return _semantic_arcs(events)
    return _rule_based_arcs(events)


def _semantic_arcs(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Build arcs using sentence-transformer cosine similarity.

    The text fed to the embedder is: title + summary (first 200 chars).
    This gives the model enough signal to find topically related events
    regardless of whether they share category labels.
    """
    texts = [
        f"{e['title']} {str(e.get('summary', ''))[:200]}"
        for e in events
    ]
    embeddings = embed_batch(texts)

    arcs: List[Dict[str, Any]] = []
    seen: set = set()

    for i in range(len(events)):
        for j in range(i + 1, len(events)):
            pair_key = (events[i]["id"], events[j]["id"])
            if pair_key in seen:
                continue

            sim = cosine_similarity(embeddings[i], embeddings[j])
            if sim < SEMANTIC_THRESHOLD:
                continue

            rel_type = "causal" if sim >= CAUSAL_THRESHOLD else "semantic"

            # Use the higher-severity event's category for arc colour
            primary_cat = (
                events[i]["category"]
                if events[i].get("severity", 3) >= events[j].get("severity", 3)
                else events[j]["category"]
            )

            arcs.append({
                "id": str(uuid.uuid4()),
                "source_event_id": events[i]["id"],
                "target_event_id": events[j]["id"],
                "source_lat": events[i]["lat"],
                "source_lng": events[i]["lng"],
                "target_lat": events[j]["lat"],
                "target_lng": events[j]["lng"],
                "relationship_type": rel_type,
                "strength": round(sim, 3),
                "category": primary_cat,
                "similarity_score": round(sim, 3),
            })
            seen.add(pair_key)

    arcs.sort(key=lambda a: a["strength"], reverse=True)
    return arcs[:MAX_ARCS]


def _rule_based_arcs(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Legacy fallback using the static category affinity matrix."""
    arcs: List[Dict[str, Any]] = []
    seen: set = set()

    for i, ea in enumerate(events):
        for j, eb in enumerate(events):
            if i >= j:
                continue
            pair_key = tuple(sorted([ea["id"], eb["id"]]))
            if pair_key in seen:
                continue

            cat_a = ea.get("category", "markets")
            cat_b = eb.get("category", "markets")
            region_a = ea.get("region", "Global")
            region_b = eb.get("region", "Global")

            affinity = CATEGORY_AFFINITY.get(tuple(sorted([cat_a, cat_b])), 0.0)  # type: ignore
            if affinity < 0.3:
                continue

            if region_a == region_b:
                reg_str = 0.3
            elif frozenset([region_a, region_b]) in HIGH_CONNECTIVITY_PAIRS:
                reg_str = 0.7
            else:
                reg_str = 0.5

            strength = affinity * 0.7 + reg_str * 0.3
            if strength < 0.45:
                continue

            primary_cat = cat_a if ea.get("severity", 3) >= eb.get("severity", 3) else cat_b
            rel_type = "causal" if affinity >= 0.8 else "correlated"

            arcs.append({
                "id": str(uuid.uuid4()),
                "source_event_id": ea["id"],
                "target_event_id": eb["id"],
                "source_lat": ea["lat"],
                "source_lng": ea["lng"],
                "target_lat": eb["lat"],
                "target_lng": eb["lng"],
                "relationship_type": rel_type,
                "strength": round(strength, 2),
                "category": primary_cat,
                "similarity_score": round(strength, 2),
            })
            seen.add(pair_key)

    arcs.sort(key=lambda a: a["strength"], reverse=True)
    return arcs[:MAX_ARCS]
