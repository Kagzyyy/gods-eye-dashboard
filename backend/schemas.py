from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class ConsequencePrediction(BaseModel):
    description: str
    affected_asset: str
    direction: str
    magnitude: str
    probability: float


class MarketImpact(BaseModel):
    market: str
    region: str
    impact: str
    confidence: float


class FinBERTSentiment(BaseModel):
    sentiment: str
    bullish_prob: float
    bearish_prob: float
    neutral_prob: float
    confidence: float
    source: str   # "finbert" | "keyword"


class MarketRegimeInfo(BaseModel):
    vix: float
    volatility_regime: str
    equity_trend: str
    usd_strength: str
    spy_20d_return_pct: float
    dxy_20d_return_pct: float
    regime_summary: str
    source: str   # "live" | "fallback"


class EventAnalysisResponse(BaseModel):
    id: str
    event_id: str
    analyzed_at: str
    consequences_1d: List[ConsequencePrediction]
    consequences_3d: List[ConsequencePrediction]
    consequences_7d: List[ConsequencePrediction]
    affected_markets: List[MarketImpact]
    related_themes: List[str]
    connected_regions: List[str]
    overall_confidence: float
    sentiment: str
    # ML metadata fields
    finbert_sentiment: Optional[FinBERTSentiment] = None
    embedding_model: Optional[str] = None
    rag_context_count: Optional[int] = None


class GeoEventResponse(BaseModel):
    id: str
    title: str
    summary: Optional[str]
    source_url: Optional[str]
    source_name: Optional[str]
    published_at: str
    category: str
    lat: float
    lng: float
    location_name: Optional[str]
    severity: int
    is_analyzed: bool
    analysis: Optional[EventAnalysisResponse] = None


class ArcResponse(BaseModel):
    id: str
    source_event_id: str
    target_event_id: str
    source_lat: float
    source_lng: float
    target_lat: float
    target_lng: float
    relationship_type: str
    strength: float
    category: str
    similarity_score: Optional[float] = None


class RefreshResponse(BaseModel):
    status: str
    events_fetched: int
    events_analyzed: int
    message: str


class HealthResponse(BaseModel):
    status: str
    last_refresh: Optional[str]
    event_count: int
    backend_mode: str
    ml_services: dict  # which ML services are active
