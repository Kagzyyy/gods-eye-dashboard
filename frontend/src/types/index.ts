export type Category =
  | 'monetary_policy'
  | 'energy'
  | 'geopolitical'
  | 'trade'
  | 'inflation'
  | 'markets'

export type Sentiment = 'bullish' | 'bearish' | 'neutral' | 'volatile'
export type Direction = 'up' | 'down' | 'volatile' | 'neutral'
export type Magnitude = 'low' | 'medium' | 'high'
export type Impact = 'positive' | 'negative' | 'neutral'
export type RelType = 'causal' | 'correlated'

export interface ConsequencePrediction {
  description: string
  affected_asset: string
  direction: Direction
  magnitude: Magnitude
  probability: number
}

export interface MarketImpact {
  market: string
  region: string
  impact: Impact
  confidence: number
}

export interface FinBERTSentiment {
  sentiment: string
  bullish_prob: number
  bearish_prob: number
  neutral_prob: number
  confidence: number
  source: 'finbert' | 'keyword'
}

export interface EventAnalysis {
  id: string
  event_id: string
  analyzed_at: string
  consequences_1d: ConsequencePrediction[]
  consequences_3d: ConsequencePrediction[]
  consequences_7d: ConsequencePrediction[]
  affected_markets: MarketImpact[]
  related_themes: string[]
  connected_regions: string[]
  overall_confidence: number
  sentiment: Sentiment
  // ML metadata
  finbert_sentiment?: FinBERTSentiment
  embedding_model?: string
  rag_context_count?: number
}

export interface GeoEvent {
  id: string
  title: string
  summary?: string
  source_url?: string
  source_name?: string
  published_at: string
  category: Category
  lat: number
  lng: number
  location_name?: string
  severity: number
  is_analyzed: boolean
  analysis?: EventAnalysis
}

export interface GlobeArc {
  id: string
  source_event_id: string
  target_event_id: string
  source_lat: number
  source_lng: number
  target_lat: number
  target_lng: number
  relationship_type: RelType
  strength: number
  category: Category
}

export const CATEGORY_COLORS: Record<Category, string> = {
  monetary_policy: '#0a84ff',
  energy: '#ff8c00',
  geopolitical: '#ff2d55',
  trade: '#ffd60a',
  inflation: '#bf5af2',
  markets: '#00ff88',
}

export const CATEGORY_LABELS: Record<Category, string> = {
  monetary_policy: 'Monetary Policy',
  energy: 'Energy',
  geopolitical: 'Geopolitical',
  trade: 'Trade',
  inflation: 'Inflation',
  markets: 'Markets',
}

export const SENTIMENT_COLORS: Record<Sentiment, string> = {
  bullish: '#00ff88',
  bearish: '#ff2d55',
  neutral: '#8e8e93',
  volatile: '#ffd60a',
}

export const DIRECTION_ICONS: Record<Direction, string> = {
  up: '↑',
  down: '↓',
  volatile: '↕',
  neutral: '→',
}
