"""
Claude API integration for macroeconomic consequence analysis.

ML enhancements over the baseline version:
1. RAG (Retrieval-Augmented Generation)
   - Embeds the article with sentence-transformers
   - Retrieves top-5 semantically similar past events from ChromaDB
   - Injects their titles, categories and sentiments as historical context
   - Effect: Claude references real precedents → fewer hallucinated probabilities

2. Market Regime Context (yfinance)
   - Fetches live VIX, S&P 500 20d return, DXY 20d return
   - Summarises the current macro risk environment
   - Effect: directional predictions adapt to risk-on vs risk-off conditions

3. FinBERT Sentiment Override
   - Runs ProsusAI/finbert on the article text before calling Claude
   - Uses the FinBERT label and confidence to anchor the prompt
   - Effect: sentiment field is calibrated by a trained model, not guessed

4. Tool-use structured output
   - Forces Claude to call record_macro_analysis(args) with strict JSON schema
   - No free-text parsing needed
"""

from __future__ import annotations
import json
from typing import Optional, Dict, Any, List

from config import get_settings

settings = get_settings()

# ── Tool schema ───────────────────────────────────────────────────────────────

ANALYSIS_TOOL = {
    "name": "record_macro_analysis",
    "description": "Record the complete macroeconomic consequence analysis for a news event.",
    "input_schema": {
        "type": "object",
        "properties": {
            "consequences_1d": {
                "type": "array",
                "description": "Consequences within 24 hours",
                "items": {
                    "type": "object",
                    "properties": {
                        "description":    {"type": "string"},
                        "affected_asset": {"type": "string"},
                        "direction":      {"type": "string", "enum": ["up", "down", "volatile", "neutral"]},
                        "magnitude":      {"type": "string", "enum": ["low", "medium", "high"]},
                        "probability":    {"type": "number", "minimum": 0, "maximum": 1},
                    },
                    "required": ["description", "affected_asset", "direction", "magnitude", "probability"],
                },
            },
            "consequences_3d": {
                "type": "array",
                "description": "Consequences within 3 days",
                "items": {
                    "type": "object",
                    "properties": {
                        "description":    {"type": "string"},
                        "affected_asset": {"type": "string"},
                        "direction":      {"type": "string", "enum": ["up", "down", "volatile", "neutral"]},
                        "magnitude":      {"type": "string", "enum": ["low", "medium", "high"]},
                        "probability":    {"type": "number", "minimum": 0, "maximum": 1},
                    },
                    "required": ["description", "affected_asset", "direction", "magnitude", "probability"],
                },
            },
            "consequences_7d": {
                "type": "array",
                "description": "Consequences within 7 days",
                "items": {
                    "type": "object",
                    "properties": {
                        "description":    {"type": "string"},
                        "affected_asset": {"type": "string"},
                        "direction":      {"type": "string", "enum": ["up", "down", "volatile", "neutral"]},
                        "magnitude":      {"type": "string", "enum": ["low", "medium", "high"]},
                        "probability":    {"type": "number", "minimum": 0, "maximum": 1},
                    },
                    "required": ["description", "affected_asset", "direction", "magnitude", "probability"],
                },
            },
            "affected_markets": {
                "type": "array",
                "description": "Markets directly impacted",
                "items": {
                    "type": "object",
                    "properties": {
                        "market":     {"type": "string"},
                        "region":     {"type": "string"},
                        "impact":     {"type": "string", "enum": ["positive", "negative", "neutral"]},
                        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
                    },
                    "required": ["market", "region", "impact", "confidence"],
                },
            },
            "related_themes":    {"type": "array", "items": {"type": "string"}},
            "connected_regions": {"type": "array", "items": {"type": "string"}},
            "overall_confidence": {
                "type": "number", "description": "Confidence 0.0–1.0", "minimum": 0, "maximum": 1
            },
            "sentiment": {
                "type": "string",
                "enum": ["bullish", "bearish", "neutral", "volatile"],
            },
        },
        "required": [
            "consequences_1d", "consequences_3d", "consequences_7d",
            "affected_markets", "related_themes", "connected_regions",
            "overall_confidence", "sentiment",
        ],
    },
}

SYSTEM_PROMPT = """You are a senior macroeconomic intelligence analyst at a tier-1 hedge fund.

Your analysis must:
- Name exact asset classes (e.g., "US 10Y Treasury yield", "EUR/USD", "WTI Crude", "Nasdaq 100")
- Trace second-order transmission mechanisms (e.g., "higher oil → input costs → margin compression → sector rotation")
- Calibrate probabilities against the historical context and current market regime provided
- Set confidence = 0.5 when regime is unusual or historical precedents are weak
- Set confidence = 0.8+ only when precedent is strong AND regime is supportive

Call record_macro_analysis with your complete structured analysis."""


async def analyze_event(event_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    Full ML pipeline:
      1. FinBERT sentiment (if available)
      2. Embed article → RAG query for historical context
      3. Fetch market regime
      4. Build enriched Claude prompt
      5. Claude tool_use → structured JSON
    """
    # ── Step 1: FinBERT sentiment ──────────────────────────────────────────────
    finbert_result = None
    try:
        from services.finbert_sentiment import analyze as finbert_analyze, is_available as finbert_ok
        if finbert_ok():
            text_for_sentiment = f"{event_data['title']}. {event_data.get('summary', '')}"
            finbert_result = finbert_analyze(text_for_sentiment)
    except Exception as e:
        print(f"[claude_analyzer] FinBERT error: {e}")

    # ── Step 2: Embed + RAG ────────────────────────────────────────────────────
    similar_events: List[Dict[str, Any]] = []
    embedding = None
    try:
        from services.embedder import embed as get_embedding, is_available as emb_ok
        from services.vector_store import query_similar, upsert_event, is_available as vs_ok

        if emb_ok():
            text_to_embed = f"{event_data['title']} {event_data.get('summary', '')}"
            embedding = get_embedding(text_to_embed)

            if vs_ok():
                similar_events = query_similar(
                    embedding=embedding,
                    n=5,
                    exclude_id=event_data["id"],
                )
    except Exception as e:
        print(f"[claude_analyzer] Embedding/RAG error: {e}")

    # ── Step 3: Market regime ──────────────────────────────────────────────────
    regime_summary = ""
    try:
        from services.market_regime import get_regime
        regime = get_regime()
        regime_summary = regime["regime_summary"]
    except Exception as e:
        print(f"[claude_analyzer] Market regime error: {e}")

    # ── Step 4: Build enriched prompt ─────────────────────────────────────────
    if not settings.ANTHROPIC_API_KEY:
        result = get_template_analysis(event_data, finbert_result)
        await _store_in_vector_db(event_data, embedding)
        return result

    finbert_hint = ""
    if finbert_result:
        finbert_hint = (
            f"\n**FinBERT Sentiment (fine-tuned BERT on 60K financial texts):**\n"
            f"  {finbert_result['sentiment'].upper()} — "
            f"bullish {finbert_result['bullish_prob']:.0%} | "
            f"bearish {finbert_result['bearish_prob']:.0%} | "
            f"neutral {finbert_result['neutral_prob']:.0%}\n"
            f"  Use this as a strong prior for your sentiment field. "
            f"Override only if macro context clearly contradicts it.\n"
        )

    rag_context = ""
    if similar_events:
        rag_context = "\n**Semantically Similar Historical Events (from vector DB):**\n"
        for s in similar_events:
            meta = s.get("metadata", {})
            rag_context += (
                f"  • [{meta.get('category', '?')}] {s['document'][:120]} "
                f"(similarity={s['similarity_score']:.2f})\n"
            )
        rag_context += (
            "  Reference these precedents when setting consequence probabilities. "
            "If a similar event historically caused a specific outcome, weight that outcome higher.\n"
        )

    regime_block = ""
    if regime_summary:
        regime_block = f"\n**Current Market Regime:**\n  {regime_summary}\n"

    user_prompt = f"""Analyze this macroeconomic event and call record_macro_analysis with your predictions:

**Event:** {event_data['title']}
**Summary:** {event_data.get('summary', event_data['title'])}
**Location:** {event_data.get('location_name', 'Global')}
**Category:** {event_data.get('category', 'markets').replace('_', ' ').title()}
**Severity:** {event_data.get('severity', 3)}/5
{finbert_hint}{rag_context}{regime_block}
Think step-by-step:
1. What is the direct first-order market impact within 24h?
2. What second-order transmission mechanisms activate over 3 days?
3. What structural repricing happens by day 7?
4. How does the current regime ({regime_summary[:80] if regime_summary else 'neutral'}) amplify or dampen typical effects?"""

    # ── Step 5: Claude API call ────────────────────────────────────────────────
    result = None
    try:
        from anthropic import AsyncAnthropic
        client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        response = await client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            tools=[ANALYSIS_TOOL],
            tool_choice={"type": "tool", "name": "record_macro_analysis"},
            messages=[{"role": "user", "content": user_prompt}],
        )
        for block in response.content:
            if block.type == "tool_use" and block.name == "record_macro_analysis":
                result = dict(block.input)
                # Attach FinBERT sentiment metadata
                if finbert_result:
                    result["finbert_sentiment"] = finbert_result
                break
    except Exception as e:
        print(f"[claude_analyzer] Claude API error: {e}")
        result = get_template_analysis(event_data, finbert_result)

    # ── Store in vector DB for future RAG ─────────────────────────────────────
    await _store_in_vector_db(event_data, embedding)

    return result


async def _store_in_vector_db(event_data: Dict[str, Any], embedding: Optional[List[float]]):
    """Store the event in ChromaDB so future events can retrieve it as historical context."""
    if embedding is None:
        return
    try:
        from services.vector_store import upsert_event, is_available as vs_ok
        if vs_ok():
            upsert_event(
                event_id=event_data["id"],
                text=f"{event_data['title']} {event_data.get('summary', '')}",
                embedding=embedding,
                metadata={
                    "category":      event_data.get("category", "markets"),
                    "severity":      event_data.get("severity", 3),
                    "location":      event_data.get("location_name", "Global"),
                    "published_at":  str(event_data.get("published_at", "")),
                },
            )
    except Exception as e:
        print(f"[claude_analyzer] Vector DB store error: {e}")


# ── Template fallback ──────────────────────────────────────────────────────────

def get_template_analysis(event_data: Dict[str, Any], finbert_result=None) -> Dict[str, Any]:
    """Structured template analysis used when Claude API is unavailable."""
    category = event_data.get("category", "markets")
    severity = event_data.get("severity", 3)

    # If FinBERT ran, use its sentiment instead of the category default
    if finbert_result:
        sentiment = finbert_result["sentiment"]
        if sentiment == "neutral" and category == "monetary_policy":
            sentiment = "volatile"
    else:
        sentiment = _default_sentiment(category)

    templates = _get_templates()
    base = templates.get(category, templates["markets"])
    base["sentiment"] = sentiment
    if finbert_result:
        base["finbert_sentiment"] = finbert_result
    return base


def _default_sentiment(category: str) -> str:
    return {
        "monetary_policy": "volatile",
        "energy": "volatile",
        "geopolitical": "bearish",
        "trade": "volatile",
        "inflation": "bearish",
        "markets": "neutral",
    }.get(category, "neutral")


def _get_templates():
    return {
        "monetary_policy": {
            "consequences_1d": [
                {"description": "Short-term bonds reprice as rate peak expectations shift", "affected_asset": "2Y Treasury Yield", "direction": "up", "magnitude": "high", "probability": 0.85},
                {"description": "USD strengthens on hawkish forward guidance", "affected_asset": "USD Index (DXY)", "direction": "up", "magnitude": "medium", "probability": 0.75},
            ],
            "consequences_3d": [
                {"description": "Equity risk premium rises; growth stocks underperform", "affected_asset": "S&P 500 / Nasdaq", "direction": "down", "magnitude": "medium", "probability": 0.70},
                {"description": "Gold under pressure from higher real yields", "affected_asset": "Gold (XAU/USD)", "direction": "down", "magnitude": "medium", "probability": 0.65},
            ],
            "consequences_7d": [
                {"description": "Yield curve reprices across maturities", "affected_asset": "10Y–2Y Yield Spread", "direction": "volatile", "magnitude": "high", "probability": 0.80},
                {"description": "EM currencies face capital outflow pressure", "affected_asset": "EM Currency Basket", "direction": "down", "magnitude": "medium", "probability": 0.72},
            ],
            "affected_markets": [
                {"market": "US Treasuries", "region": "North America", "impact": "negative", "confidence": 0.90},
                {"market": "US Equities", "region": "North America", "impact": "negative", "confidence": 0.75},
                {"market": "EUR/USD", "region": "Europe", "impact": "negative", "confidence": 0.70},
                {"market": "Emerging Markets", "region": "Global", "impact": "negative", "confidence": 0.80},
            ],
            "related_themes": ["Rate Cycle", "Yield Curve", "Dollar Strength", "Liquidity"],
            "connected_regions": ["North America", "Europe", "Emerging Markets"],
            "overall_confidence": 0.82,
        },
        "energy": {
            "consequences_1d": [
                {"description": "Energy stocks rally on supply constraint narrative", "affected_asset": "XLE Energy ETF", "direction": "up", "magnitude": "high", "probability": 0.88},
                {"description": "WTI/Brent crude spikes immediately on supply shock", "affected_asset": "WTI Crude Oil", "direction": "up", "magnitude": "high", "probability": 0.90},
            ],
            "consequences_3d": [
                {"description": "Airline and transport margins compress on fuel costs", "affected_asset": "Airlines ETF (JETS)", "direction": "down", "magnitude": "medium", "probability": 0.78},
                {"description": "Shipping rates rise as oil exporters renegotiate", "affected_asset": "Baltic Dry Index", "direction": "up", "magnitude": "medium", "probability": 0.65},
            ],
            "consequences_7d": [
                {"description": "Inflation expectations tick higher via energy component", "affected_asset": "5Y Breakeven Inflation", "direction": "up", "magnitude": "medium", "probability": 0.72},
                {"description": "Rate cut timeline pushed back on energy-driven CPI", "affected_asset": "Fed Funds Futures", "direction": "volatile", "magnitude": "medium", "probability": 0.68},
            ],
            "affected_markets": [
                {"market": "Crude Oil", "region": "Global", "impact": "positive", "confidence": 0.92},
                {"market": "Energy Equities", "region": "Global", "impact": "positive", "confidence": 0.85},
                {"market": "Inflation Expectations", "region": "Global", "impact": "negative", "confidence": 0.75},
                {"market": "Airline / Transport", "region": "North America", "impact": "negative", "confidence": 0.82},
            ],
            "related_themes": ["Commodity Supercycle", "Inflation", "OPEC Strategy", "Energy Transition"],
            "connected_regions": ["Middle East", "North America", "Europe", "Asia"],
            "overall_confidence": 0.78,
        },
        "geopolitical": {
            "consequences_1d": [
                {"description": "Flight to safety: gold, CHF, JPY surge", "affected_asset": "Gold (XAU/USD)", "direction": "up", "magnitude": "high", "probability": 0.87},
                {"description": "Risk assets sell off on uncertainty spike", "affected_asset": "Global Equity Indices", "direction": "down", "magnitude": "high", "probability": 0.82},
            ],
            "consequences_3d": [
                {"description": "VIX elevated as investors hedge tail risk", "affected_asset": "VIX Volatility Index", "direction": "up", "magnitude": "high", "probability": 0.85},
                {"description": "Defense stocks outperform on spending expectations", "affected_asset": "Defense Sector ETF (ITA)", "direction": "up", "magnitude": "medium", "probability": 0.80},
            ],
            "consequences_7d": [
                {"description": "Commodity supply risk premium stays elevated", "affected_asset": "Bloomberg Commodity Index", "direction": "up", "magnitude": "medium", "probability": 0.70},
                {"description": "Supply chain risk repriced across sectors", "affected_asset": "Global Supply Chain ETF", "direction": "down", "magnitude": "medium", "probability": 0.73},
            ],
            "affected_markets": [
                {"market": "Gold", "region": "Global", "impact": "positive", "confidence": 0.90},
                {"market": "US Treasuries", "region": "North America", "impact": "positive", "confidence": 0.85},
                {"market": "Global Equities", "region": "Global", "impact": "negative", "confidence": 0.80},
                {"market": "Oil", "region": "Middle East", "impact": "positive", "confidence": 0.78},
            ],
            "related_themes": ["Risk-Off", "Safe Haven", "Supply Chain", "Geopolitical Premium"],
            "connected_regions": ["Middle East", "Europe", "North America", "Asia"],
            "overall_confidence": 0.75,
        },
        "trade": {
            "consequences_1d": [
                {"description": "Targeted sector stocks sell off on tariff announcement", "affected_asset": "Affected Industry Stocks", "direction": "down", "magnitude": "high", "probability": 0.85},
                {"description": "Yuan weakens on escalation concerns", "affected_asset": "USD/CNY", "direction": "up", "magnitude": "medium", "probability": 0.75},
            ],
            "consequences_3d": [
                {"description": "Supply chain companies reassess sourcing strategies", "affected_asset": "Logistics Sector", "direction": "volatile", "magnitude": "medium", "probability": 0.70},
                {"description": "Bonds rally as growth concerns emerge from trade friction", "affected_asset": "10Y Treasury", "direction": "down", "magnitude": "low", "probability": 0.65},
            ],
            "consequences_7d": [
                {"description": "Corporate earnings guidance revised for affected sectors", "affected_asset": "S&P 500 Earnings Estimates", "direction": "down", "magnitude": "medium", "probability": 0.72},
                {"description": "Alternative suppliers in third countries see equity gains", "affected_asset": "Vietnam/Mexico ETFs", "direction": "up", "magnitude": "medium", "probability": 0.68},
            ],
            "affected_markets": [
                {"market": "Chinese Equities", "region": "Asia", "impact": "negative", "confidence": 0.88},
                {"market": "USD/CNY", "region": "Asia", "impact": "negative", "confidence": 0.80},
                {"market": "Supply Chain Stocks", "region": "Global", "impact": "negative", "confidence": 0.75},
                {"market": "US Consumer Prices", "region": "North America", "impact": "negative", "confidence": 0.72},
            ],
            "related_themes": ["Trade War", "Supply Chain Resilience", "Deglobalization", "Tariff Impact"],
            "connected_regions": ["North America", "Asia", "Southeast Asia"],
            "overall_confidence": 0.74,
        },
        "inflation": {
            "consequences_1d": [
                {"description": "Bonds sell off as rate cut hopes diminish further", "affected_asset": "10Y Treasury", "direction": "up", "magnitude": "medium", "probability": 0.82},
                {"description": "Rate-sensitive sectors (REITs, Utilities) underperform", "affected_asset": "REIT ETF (VNQ)", "direction": "down", "magnitude": "medium", "probability": 0.78},
            ],
            "consequences_3d": [
                {"description": "Rate cut timeline pushed out 2–3 months", "affected_asset": "Fed Funds Rate Futures", "direction": "volatile", "magnitude": "high", "probability": 0.85},
                {"description": "Consumer discretionary faces spending headwinds", "affected_asset": "XLY Consumer Discretionary", "direction": "down", "magnitude": "medium", "probability": 0.70},
            ],
            "consequences_7d": [
                {"description": "TIPS outperform nominal bonds on inflation premium", "affected_asset": "TIPS ETF (TIP)", "direction": "up", "magnitude": "medium", "probability": 0.75},
                {"description": "Commodities buoyed as inflation hedge demand rises", "affected_asset": "Bloomberg Commodity Index", "direction": "up", "magnitude": "low", "probability": 0.65},
            ],
            "affected_markets": [
                {"market": "Government Bonds", "region": "Global", "impact": "negative", "confidence": 0.85},
                {"market": "Consumer Stocks", "region": "Global", "impact": "negative", "confidence": 0.75},
                {"market": "TIPS / Inflation Linkers", "region": "North America", "impact": "positive", "confidence": 0.80},
                {"market": "Commodities", "region": "Global", "impact": "positive", "confidence": 0.70},
            ],
            "related_themes": ["CPI", "Rate Path", "Real Yields", "Purchasing Power"],
            "connected_regions": ["Europe", "North America", "Global"],
            "overall_confidence": 0.79,
        },
        "markets": {
            "consequences_1d": [
                {"description": "Equity markets respond to macro growth signal", "affected_asset": "S&P 500", "direction": "volatile", "magnitude": "medium", "probability": 0.72},
                {"description": "Credit spreads shift on growth uncertainty", "affected_asset": "Investment Grade Credit", "direction": "volatile", "magnitude": "low", "probability": 0.65},
            ],
            "consequences_3d": [
                {"description": "Analyst revisions cascade through sector estimates", "affected_asset": "Sector ETFs", "direction": "volatile", "magnitude": "medium", "probability": 0.68},
                {"description": "Currency markets reflect shifting growth differentials", "affected_asset": "G10 FX Basket", "direction": "volatile", "magnitude": "medium", "probability": 0.70},
            ],
            "consequences_7d": [
                {"description": "Earnings guidance updates provide directional clarity", "affected_asset": "Equity Indices", "direction": "volatile", "magnitude": "medium", "probability": 0.75},
                {"description": "Bond markets stabilize as growth picture clarifies", "affected_asset": "Global Government Bonds", "direction": "neutral", "magnitude": "low", "probability": 0.65},
            ],
            "affected_markets": [
                {"market": "Global Equities", "region": "Global", "impact": "neutral", "confidence": 0.70},
                {"market": "FX Markets", "region": "Global", "impact": "neutral", "confidence": 0.65},
                {"market": "Credit Markets", "region": "Global", "impact": "neutral", "confidence": 0.65},
            ],
            "related_themes": ["Growth Outlook", "Risk Appetite", "Earnings", "Valuations"],
            "connected_regions": ["Global"],
            "overall_confidence": 0.68,
        },
    }
