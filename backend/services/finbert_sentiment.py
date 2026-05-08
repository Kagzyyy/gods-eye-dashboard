"""
FinBERT financial sentiment classification.

Model: ProsusAI/finbert
- A BERT-base model fine-tuned on ~60 000 financial news sentences
- Three classes: positive (bullish), negative (bearish), neutral
- Size: ~420 MB (downloaded to ~/.cache/huggingface/ on first use)
- Speed: ~100 ms per article on CPU

Outputs calibrated probabilities for all three classes, which the dashboard
uses to replace the template-based sentiment field that Claude guesses.

Falls back gracefully to keyword scoring if transformers is not installed.
"""

from __future__ import annotations
from typing import TypedDict

_pipeline = None
_FINBERT_AVAILABLE = False

try:
    from transformers import pipeline as hf_pipeline
    _FINBERT_AVAILABLE = True
except ImportError:
    pass


class SentimentResult(TypedDict):
    sentiment: str          # "bullish" | "bearish" | "neutral"
    bullish_prob: float     # 0.0 – 1.0
    bearish_prob: float
    neutral_prob: float
    confidence: float       # max of the three
    source: str             # "finbert" | "keyword"


def _load_pipeline():
    global _pipeline
    if _pipeline is None and _FINBERT_AVAILABLE:
        print("[finbert] Loading ProsusAI/finbert (first run downloads ~420 MB)...")
        _pipeline = hf_pipeline(
            "text-classification",
            model="ProsusAI/finbert",
            tokenizer="ProsusAI/finbert",
            return_all_scores=True,
            device=-1,          # CPU; set to 0 for GPU
        )
        print("[finbert] Model loaded.")
    return _pipeline


def analyze(text: str) -> SentimentResult:
    """
    Run FinBERT sentiment on text.
    Truncates to 512 tokens (BERT limit).
    """
    pipe = _load_pipeline()
    if pipe is not None:
        try:
            scores = pipe(text[:512], truncation=True)[0]
            # scores = [{"label": "positive", "score": 0.9}, ...]
            label_map = {"positive": "bullish", "negative": "bearish", "neutral": "neutral"}
            mapped = {label_map[s["label"]]: s["score"] for s in scores}
            best = max(mapped, key=mapped.get)  # type: ignore
            return SentimentResult(
                sentiment=best,
                bullish_prob=mapped.get("bullish", 0.0),
                bearish_prob=mapped.get("bearish", 0.0),
                neutral_prob=mapped.get("neutral", 0.0),
                confidence=mapped[best],
                source="finbert",
            )
        except Exception as e:
            print(f"[finbert] Inference error: {e}. Falling back to keyword.")

    return _keyword_sentiment(text)


def is_available() -> bool:
    return _FINBERT_AVAILABLE and _load_pipeline() is not None


# ── Keyword fallback ───────────────────────────────────────────────────────────

_BULLISH_WORDS = {
    "surge", "rally", "gain", "rise", "boost", "recover", "outperform",
    "beat", "record", "high", "growth", "bullish", "optimism", "strong",
    "expand", "upgrade", "positive", "improve", "exceed",
}
_BEARISH_WORDS = {
    "fall", "drop", "plunge", "crash", "decline", "miss", "weak", "crisis",
    "recession", "default", "debt", "cut", "loss", "bearish", "concern",
    "fear", "risk", "warning", "downgrade", "negative", "worsen", "shrink",
}


def _keyword_sentiment(text: str) -> SentimentResult:
    words = set(text.lower().split())
    b_score = sum(1 for w in _BULLISH_WORDS if w in words)
    n_score = sum(1 for w in _BEARISH_WORDS if w in words)
    total = b_score + n_score or 1
    bull_p = b_score / total
    bear_p = n_score / total
    neut_p = 1 - bull_p - bear_p
    neut_p = max(0.0, neut_p)

    if bull_p > bear_p and bull_p > 0.4:
        sentiment, confidence = "bullish", bull_p
    elif bear_p > bull_p and bear_p > 0.4:
        sentiment, confidence = "bearish", bear_p
    else:
        sentiment, confidence = "neutral", max(0.5, neut_p)

    return SentimentResult(
        sentiment=sentiment,
        bullish_prob=round(bull_p, 3),
        bearish_prob=round(bear_p, 3),
        neutral_prob=round(neut_p, 3),
        confidence=round(confidence, 3),
        source="keyword",
    )
