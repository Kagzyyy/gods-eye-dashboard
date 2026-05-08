"""
ChromaDB vector store for RAG (Retrieval-Augmented Generation).

Each analyzed event is stored with its embedding. When Claude analyzes a new event,
we retrieve the 5 most semantically similar past events and inject them as context.
This grounds predictions in historical precedent rather than pure LLM pattern-matching.

Storage: local persistent DB at ./chroma_db/ (created automatically)
"""

from __future__ import annotations
from typing import List, Dict, Any, Optional

_client = None
_collection = None
_CHROMA_AVAILABLE = False

try:
    import chromadb
    _CHROMA_AVAILABLE = True
except ImportError:
    pass


def _get_collection():
    global _client, _collection
    if not _CHROMA_AVAILABLE:
        return None
    if _collection is None:
        _client = chromadb.PersistentClient(path="./chroma_db")
        _collection = _client.get_or_create_collection(
            name="macro_events",
            metadata={"hnsw:space": "cosine"},  # cosine distance for similarity search
        )
    return _collection


def upsert_event(
    event_id: str,
    text: str,
    embedding: List[float],
    metadata: Dict[str, Any],
) -> None:
    """Store or update an event's embedding in the vector DB."""
    col = _get_collection()
    if col is None:
        return
    # ChromaDB metadata values must be str/int/float/bool
    safe_meta = {
        k: str(v) if not isinstance(v, (str, int, float, bool)) else v
        for k, v in metadata.items()
    }
    try:
        col.upsert(
            ids=[event_id],
            embeddings=[embedding],
            documents=[text],
            metadatas=[safe_meta],
        )
    except Exception as e:
        print(f"[vector_store] Upsert failed: {e}")


def query_similar(
    embedding: List[float],
    n: int = 5,
    exclude_id: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Retrieve the n most semantically similar events from the store.

    Returns list of dicts: {id, document, metadata, similarity_score}
    where similarity_score is in [0, 1] (1 = identical).
    """
    col = _get_collection()
    if col is None or col.count() == 0:
        return []

    n_results = min(n + (1 if exclude_id else 0), col.count())
    try:
        results = col.query(
            query_embeddings=[embedding],
            n_results=n_results,
            include=["documents", "metadatas", "distances"],
        )
    except Exception as e:
        print(f"[vector_store] Query failed: {e}")
        return []

    items = []
    for i, doc_id in enumerate(results["ids"][0]):
        if doc_id == exclude_id:
            continue
        # ChromaDB cosine distance: 0 = identical, 2 = opposite → convert to similarity
        distance = results["distances"][0][i]
        similarity = max(0.0, 1.0 - distance / 2.0)
        items.append({
            "id": doc_id,
            "document": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "similarity_score": round(similarity, 3),
        })
        if len(items) >= n:
            break
    return items


def count() -> int:
    col = _get_collection()
    return col.count() if col else 0


def is_available() -> bool:
    return _CHROMA_AVAILABLE
