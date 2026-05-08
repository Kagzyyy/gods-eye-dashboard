"""
Sentence-Transformer embedding service.

Model: all-MiniLM-L6-v2
- Size: ~80 MB (downloaded on first use to ~/.cache/huggingface/)
- Output: 384-dimensional dense vectors
- Speed: ~5ms per sentence on CPU
- Accuracy: Strong on semantic similarity for short English texts

Falls back to a simple TF-IDF-style bag-of-words if the library is not installed.
"""

from __future__ import annotations
import math
import re
from collections import Counter
from typing import List

# ── Lazy model holder ─────────────────────────────────────────────────────────
_model = None
_ST_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    import numpy as np
    _ST_AVAILABLE = True
except ImportError:
    pass


def _load_model():
    global _model
    if _model is None and _ST_AVAILABLE:
        print("[embedder] Loading all-MiniLM-L6-v2 (first run downloads ~80 MB)...")
        _model = SentenceTransformer("all-MiniLM-L6-v2")
        print("[embedder] Model loaded.")
    return _model


# ── Public API ────────────────────────────────────────────────────────────────

def embed(text: str) -> List[float]:
    """Return a 384-dim embedding vector for the given text."""
    model = _load_model()
    if model is not None:
        import numpy as np
        vec = model.encode(text, convert_to_numpy=True, show_progress_bar=False)
        return vec.tolist()
    # Fallback: sparse bag-of-words with IDF-like weighting
    return _bow_embed(text)


def embed_batch(texts: List[str]) -> List[List[float]]:
    """Encode a list of texts in one efficient batch pass."""
    model = _load_model()
    if model is not None:
        import numpy as np
        vecs = model.encode(texts, convert_to_numpy=True, show_progress_bar=False, batch_size=32)
        return [v.tolist() for v in vecs]
    return [_bow_embed(t) for t in texts]


def cosine_similarity(a: List[float], b: List[float]) -> float:
    """Cosine similarity between two vectors — range [-1, 1], higher = more similar."""
    if _ST_AVAILABLE:
        import numpy as np
        a_arr, b_arr = np.array(a), np.array(b)
        denom = np.linalg.norm(a_arr) * np.linalg.norm(b_arr)
        return float(np.dot(a_arr, b_arr) / denom) if denom > 0 else 0.0

    # Pure-python fallback
    dot = sum(x * y for x, y in zip(a, b))
    mag_a = math.sqrt(sum(x * x for x in a))
    mag_b = math.sqrt(sum(y * y for y in b))
    return dot / (mag_a * mag_b) if mag_a * mag_b > 0 else 0.0


def is_available() -> bool:
    return _ST_AVAILABLE


# ── Zero-shot category classification ─────────────────────────────────────────
# Compare article embedding against category description embeddings.
# No fine-tuning required — works via semantic proximity.

CATEGORY_DESCRIPTIONS = {
    "monetary_policy": (
        "central bank interest rates monetary policy quantitative easing tightening "
        "inflation target forward guidance rate hike rate cut federal reserve ECB BOJ"
    ),
    "energy": (
        "oil crude petroleum natural gas OPEC energy prices fuel production barrels "
        "brent wti lng pipeline refinery energy transition renewable"
    ),
    "geopolitical": (
        "war military conflict sanctions invasion geopolitical tension political crisis "
        "regime change coup NATO attack nuclear weapons border dispute"
    ),
    "trade": (
        "tariffs trade war exports imports supply chain semiconductor chips WTO "
        "trade deficit customs duties trade agreement protectionism deglobalization"
    ),
    "inflation": (
        "consumer prices CPI PPI inflation deflation purchasing power cost of living "
        "price index core inflation wage growth stagflation breakeven"
    ),
    "markets": (
        "stock market equity shares GDP growth recession earnings corporate finance "
        "bonds credit default S&P 500 Nasdaq hedge fund IPO merger acquisition"
    ),
}

# Severity anchor sentences — cosine similarity to these grades the event
_SEVERITY_HIGH = (
    "emergency crisis catastrophe collapse historic crash record plunge surge panic "
    "default bankruptcy war invasion nuclear unprecedented"
)
_SEVERITY_LOW = (
    "minor update routine announcement scheduled meeting expected outcome slight change "
    "modest small marginal"
)

_cat_embeddings: dict[str, List[float]] = {}
_sev_high_emb: List[float] = []
_sev_low_emb:  List[float] = []


def _ensure_anchors():
    global _cat_embeddings, _sev_high_emb, _sev_low_emb
    if _cat_embeddings:
        return
    all_texts = list(CATEGORY_DESCRIPTIONS.values()) + [_SEVERITY_HIGH, _SEVERITY_LOW]
    vecs = embed_batch(all_texts)
    keys = list(CATEGORY_DESCRIPTIONS.keys())
    for i, k in enumerate(keys):
        _cat_embeddings[k] = vecs[i]
    _sev_high_emb = vecs[-2]
    _sev_low_emb  = vecs[-1]


def classify_category(text: str) -> str:
    """
    Zero-shot category classification using embedding cosine similarity.
    Returns the closest category label.
    """
    _ensure_anchors()
    emb = embed(text)
    best_cat, best_score = "markets", -999.0
    for cat, cat_emb in _cat_embeddings.items():
        score = cosine_similarity(emb, cat_emb)
        if score > best_score:
            best_score = score
            best_cat = cat
    return best_cat


def score_severity(text: str, category: str) -> int:
    """
    Neural severity scoring via embedding proximity to 'crisis' vs 'routine' anchors.
    Returns integer 1–5.
    """
    _ensure_anchors()
    emb = embed(text)
    sim_high = cosine_similarity(emb, _sev_high_emb)
    sim_low  = cosine_similarity(emb, _sev_low_emb)

    # Range roughly 0.1–0.6 for each similarity
    # Normalise to [0, 1] then scale to 1–5
    ratio = (sim_high - sim_low + 0.5)  # shift to positive range
    severity = max(1, min(5, round(ratio * 7)))

    # Monetary policy floor stays for market-moving events
    if category == "monetary_policy":
        severity = max(severity, 3)
    return severity


# ── Fallback bag-of-words embedding (dim=256) ─────────────────────────────────

_VOCAB: dict[str, int] = {}
_VOCAB_SIZE = 256


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z]+", text.lower())


def _idf(word: str) -> float:
    """Rough IDF: penalise very common words."""
    stop = {"the", "a", "an", "in", "of", "to", "and", "or", "is", "are", "was"}
    return 0.1 if word in stop else 1.0


def _bow_embed(text: str) -> List[float]:
    global _VOCAB
    tokens = _tokenize(text)
    vec = [0.0] * _VOCAB_SIZE
    for tok in tokens:
        if tok not in _VOCAB:
            if len(_VOCAB) < _VOCAB_SIZE:
                _VOCAB[tok] = len(_VOCAB)
            else:
                continue
        idx = _VOCAB[tok]
        vec[idx] += _idf(tok)
    # L2 normalise
    mag = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / mag for v in vec]
