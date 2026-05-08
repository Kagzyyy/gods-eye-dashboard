"""
Live market regime detection using yfinance.

Fetches VIX, S&P 500, and DXY (USD Index) to classify the current macro environment.
This context is injected into the Claude prompt so consequence predictions adapt to
the actual risk regime rather than assuming a neutral baseline.

Example regime: { vix=28.4, regime="risk-off", equity_trend="bear", usd="strong" }
→ Claude weights bearish consequences higher and notes flight-to-safety dynamics.

Cache: regime is re-fetched at most once per hour (market data doesn't need realtime).
"""

from __future__ import annotations
import time
from typing import TypedDict, Optional

_YFINANCE_AVAILABLE = False
try:
    import yfinance as yf
    _YFINANCE_AVAILABLE = True
except ImportError:
    pass

_cache: Optional[dict] = None
_cache_ts: float = 0.0
_CACHE_TTL = 3600  # 1 hour


class MarketRegime(TypedDict):
    vix: float
    volatility_regime: str      # "low" | "medium" | "high" | "extreme"
    equity_trend: str           # "strong_bull" | "bull" | "flat" | "bear" | "strong_bear"
    usd_strength: str           # "strong" | "neutral" | "weak"
    spy_20d_return_pct: float
    dxy_20d_return_pct: float
    regime_summary: str         # human-readable one-liner for Claude prompt
    source: str                 # "live" | "fallback"


def get_regime() -> MarketRegime:
    global _cache, _cache_ts
    if _cache and (time.time() - _cache_ts) < _CACHE_TTL:
        return _cache  # type: ignore

    if not _YFINANCE_AVAILABLE:
        return _fallback_regime()

    try:
        import yfinance as yf

        vix_hist   = yf.Ticker("^VIX").history(period="5d")["Close"]
        spy_hist   = yf.Ticker("SPY").history(period="1mo")["Close"]
        dxy_hist   = yf.Ticker("DX-Y.NYB").history(period="1mo")["Close"]

        if vix_hist.empty or spy_hist.empty or dxy_hist.empty:
            return _fallback_regime()

        vix   = float(vix_hist.iloc[-1])
        spy_r = float((spy_hist.iloc[-1] / spy_hist.iloc[0] - 1) * 100)
        dxy_r = float((dxy_hist.iloc[-1] / dxy_hist.iloc[0] - 1) * 100)

        # Classify volatility regime
        if vix >= 35:
            vol_regime = "extreme"
        elif vix >= 25:
            vol_regime = "high"
        elif vix >= 15:
            vol_regime = "medium"
        else:
            vol_regime = "low"

        # Classify equity trend
        if spy_r > 5:
            eq_trend = "strong_bull"
        elif spy_r > 2:
            eq_trend = "bull"
        elif spy_r < -5:
            eq_trend = "strong_bear"
        elif spy_r < -2:
            eq_trend = "bear"
        else:
            eq_trend = "flat"

        # Classify USD
        if dxy_r > 1.5:
            usd = "strong"
        elif dxy_r < -1.5:
            usd = "weak"
        else:
            usd = "neutral"

        # Natural-language summary for LLM context
        risk_on_off = "risk-off" if vol_regime in ("high", "extreme") or eq_trend in ("bear", "strong_bear") else "risk-on"
        summary = (
            f"Current market is {risk_on_off}. "
            f"VIX at {vix:.1f} ({vol_regime} volatility). "
            f"S&P 500 {spy_r:+.1f}% over 20 days ({eq_trend}). "
            f"USD {usd} ({dxy_r:+.1f}% over 20 days). "
        )
        if vol_regime in ("high", "extreme"):
            summary += "Elevated fear — safe-haven assets (gold, bonds, USD) likely to benefit more than normal. "
        if eq_trend in ("strong_bull", "bull"):
            summary += "Risk appetite is healthy — positive macro surprises amplified. "

        regime: MarketRegime = {
            "vix": round(vix, 1),
            "volatility_regime": vol_regime,
            "equity_trend": eq_trend,
            "usd_strength": usd,
            "spy_20d_return_pct": round(spy_r, 2),
            "dxy_20d_return_pct": round(dxy_r, 2),
            "regime_summary": summary,
            "source": "live",
        }
        _cache = regime
        _cache_ts = time.time()
        return regime

    except Exception as e:
        print(f"[market_regime] yfinance error: {e}. Using fallback.")
        return _fallback_regime()


def _fallback_regime() -> MarketRegime:
    return MarketRegime(
        vix=18.0,
        volatility_regime="medium",
        equity_trend="flat",
        usd_strength="neutral",
        spy_20d_return_pct=0.0,
        dxy_20d_return_pct=0.0,
        regime_summary=(
            "Market regime data unavailable. Assuming neutral baseline: "
            "medium volatility, flat equities, neutral USD."
        ),
        source="fallback",
    )


def is_available() -> bool:
    return _YFINANCE_AVAILABLE
