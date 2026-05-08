"""
Location extraction and geocoding service.

Category classification: uses zero-shot embedding similarity (embedder.py)
when sentence-transformers is available; falls back to keyword counting.

Severity scoring: uses neural embedding proximity to 'crisis' vs 'routine'
anchors when available; falls back to keyword bump logic.
"""

from __future__ import annotations
from typing import Tuple

# ── Location map ──────────────────────────────────────────────────────────────
# keyword → (lat, lng, location_name, region)
LOCATION_MAP = {
    # Central Banks
    "federal reserve": (38.8951, -77.0364, "Washington D.C.", "North America"),
    "fed ":            (38.8951, -77.0364, "Washington D.C.", "North America"),
    "fomc":            (38.8951, -77.0364, "Washington D.C.", "North America"),
    "ecb":             (50.1109,  8.6821,  "Frankfurt",       "Europe"),
    "european central bank": (50.1109, 8.6821, "Frankfurt",   "Europe"),
    "bank of japan":   (35.6762, 139.6503, "Tokyo",           "Asia"),
    "boj":             (35.6762, 139.6503, "Tokyo",           "Asia"),
    "bank of england": (51.5144,  -0.0888, "London",          "Europe"),
    "boe":             (51.5144,  -0.0888, "London",          "Europe"),
    "people's bank of china": (39.9042, 116.4074, "Beijing",  "Asia"),
    "pboc":            (39.9042, 116.4074, "Beijing",         "Asia"),
    "reserve bank of india":  (18.9388,  72.8354, "Mumbai",   "Asia"),
    "rbi":             (18.9388,  72.8354, "Mumbai",          "Asia"),
    "bank of canada":  (45.4215, -75.6972, "Ottawa",          "North America"),
    "swiss national bank": (47.3769, 8.5417, "Zurich",        "Europe"),
    "snb":             (47.3769,  8.5417,  "Zurich",          "Europe"),
    "reserve bank of australia": (-33.8688, 151.2093, "Sydney", "Oceania"),
    "rba":             (-33.8688, 151.2093, "Sydney",          "Oceania"),
    # Energy
    "opec":            (24.6877,  46.7219, "Riyadh",          "Middle East"),
    "opec+":           (24.6877,  46.7219, "Riyadh",          "Middle East"),
    "saudi aramco":    (26.2172,  50.1971, "Dhahran",         "Middle East"),
    "saudi arabia":    (24.6877,  46.7219, "Riyadh",          "Middle East"),
    # Financial hubs
    "wall street":     (40.7074, -74.0113, "New York",        "North America"),
    "new york":        (40.7128, -74.0060, "New York",        "North America"),
    "nyse":            (40.7074, -74.0113, "New York",        "North America"),
    "nasdaq":          (40.7128, -74.0060, "New York",        "North America"),
    "london":          (51.5074,  -0.1278, "London",          "Europe"),
    "tokyo":           (35.6762, 139.6503, "Tokyo",           "Asia"),
    "nikkei":          (35.6762, 139.6503, "Tokyo",           "Asia"),
    "hong kong":       (22.3193, 114.1694, "Hong Kong",       "Asia"),
    "hang seng":       (22.3193, 114.1694, "Hong Kong",       "Asia"),
    "shanghai":        (31.2304, 121.4737, "Shanghai",        "Asia"),
    "frankfurt":       (50.1109,   8.6821, "Frankfurt",       "Europe"),
    "dax":             (50.1109,   8.6821, "Frankfurt",       "Europe"),
    "singapore":       ( 1.3521, 103.8198, "Singapore",       "Asia"),
    "dubai":           (25.2048,  55.2708, "Dubai",           "Middle East"),
    "zurich":          (47.3769,   8.5417, "Zurich",          "Europe"),
    "toronto":         (43.6532, -79.3832, "Toronto",         "North America"),
    "sydney":          (-33.8688, 151.2093, "Sydney",         "Oceania"),
    "seoul":           (37.5665, 126.9780, "Seoul",           "Asia"),
    "kospi":           (37.5665, 126.9780, "Seoul",           "Asia"),
    "paris":           (48.8566,   2.3522, "Paris",           "Europe"),
    "cac":             (48.8566,   2.3522, "Paris",           "Europe"),
    "moscow":          (55.7558,  37.6173, "Moscow",          "Europe"),
    "mumbai":          (19.0760,  72.8777, "Mumbai",          "Asia"),
    "sensex":          (19.0760,  72.8777, "Mumbai",          "Asia"),
    "beijing":         (39.9042, 116.4074, "Beijing",         "Asia"),
    "brazil":          (-15.7801, -47.9292, "Brasília",       "South America"),
    "sao paulo":       (-23.5558, -46.6396, "São Paulo",      "South America"),
    "mexico":          (19.4326,  -99.1332, "Mexico City",    "North America"),
    "istanbul":        (41.0082,  28.9784, "Istanbul",        "Europe"),
    "taipei":          (25.0330, 121.5654, "Taipei",          "Asia"),
    "taiwan":          (25.0330, 121.5654, "Taipei",          "Asia"),
    # Countries
    "united states":   (38.8951, -77.0364, "Washington D.C.", "North America"),
    "u.s.":            (38.8951, -77.0364, "Washington D.C.", "North America"),
    "us ":             (38.8951, -77.0364, "Washington D.C.", "North America"),
    "america":         (38.8951, -77.0364, "Washington D.C.", "North America"),
    "china":           (39.9042, 116.4074, "Beijing",         "Asia"),
    "chinese":         (39.9042, 116.4074, "Beijing",         "Asia"),
    "europe":          (50.1109,   8.6821, "Frankfurt",       "Europe"),
    "european":        (50.1109,   8.6821, "Frankfurt",       "Europe"),
    "eurozone":        (50.1109,   8.6821, "Frankfurt",       "Europe"),
    "japan":           (35.6762, 139.6503, "Tokyo",           "Asia"),
    "japanese":        (35.6762, 139.6503, "Tokyo",           "Asia"),
    "germany":         (52.5200,  13.4050, "Berlin",          "Europe"),
    "france":          (48.8566,   2.3522, "Paris",           "Europe"),
    "uk ":             (51.5074,  -0.1278, "London",          "Europe"),
    "united kingdom":  (51.5074,  -0.1278, "London",          "Europe"),
    "britain":         (51.5074,  -0.1278, "London",          "Europe"),
    "india":           (28.6139,  77.2090, "New Delhi",       "Asia"),
    "russia":          (55.7558,  37.6173, "Moscow",          "Europe"),
    "iran":            (35.6892,  51.3890, "Tehran",          "Middle East"),
    "israel":          (31.7683,  35.2137, "Jerusalem",       "Middle East"),
    "south korea":     (37.5665, 126.9780, "Seoul",           "Asia"),
    "canada":          (45.4215, -75.6972, "Ottawa",          "North America"),
    "australia":       (-35.2809, 149.1300, "Canberra",       "Oceania"),
    "indonesia":       (-6.2088, 106.8456, "Jakarta",         "Asia"),
    "red sea":         (27.5,     36.0,    "Red Sea",         "Middle East"),
    # Orgs
    "imf":             (38.8951, -77.0364, "Washington D.C.", "North America"),
    "world bank":      (38.8951, -77.0364, "Washington D.C.", "North America"),
    "wto":             (46.2044,   6.1432, "Geneva",          "Europe"),
    "g7":              (51.5074,  -0.1278, "London",          "Europe"),
    "g20":             (38.8951, -77.0364, "Washington D.C.", "North America"),
    # Assets
    "treasury":        (38.8951, -77.0364, "Washington D.C.", "North America"),
    "bitcoin":         (37.7749, -122.4194, "San Francisco",  "North America"),
    "crypto":          (37.7749, -122.4194, "San Francisco",  "North America"),
    "gold":            (40.7074,  -74.0113, "New York",       "North America"),
    "oil":             (29.7604,  -95.3698, "Houston",        "North America"),
    "tsmc":            (25.0330,  121.5654, "Taipei",         "Asia"),
}


def extract_location(text: str) -> Tuple[float, float, str, str]:
    text_lower = text.lower()
    best_match = None
    best_score = 0
    for keyword, data in LOCATION_MAP.items():
        if keyword in text_lower:
            score = len(keyword)
            if score > best_score:
                best_score = score
                best_match = data
    if best_match:
        return best_match[0], best_match[1], best_match[2], best_match[3]
    return 38.8951, -77.0364, "Global", "Global"


# ── Category classification ────────────────────────────────────────────────────

def infer_category(text: str) -> str:
    """
    Classify using zero-shot embedding similarity when available,
    otherwise fall back to keyword counting.
    """
    try:
        from services.embedder import classify_category, is_available
        if is_available():
            return classify_category(text)
    except Exception:
        pass
    return _keyword_category(text)


def _keyword_category(text: str) -> str:
    text_lower = text.lower()
    scores = {
        "monetary_policy": sum(1 for k in [
            "rate", "federal reserve", "fed", "ecb", "central bank", "boj",
            "interest rate", "fomc", "basis points", "rate hike", "rate cut",
            "tightening", "easing", "monetary policy", "quantitative"
        ] if k in text_lower),
        "energy": sum(1 for k in [
            "oil", "opec", "crude", "natural gas", "lng", "energy", "petroleum",
            "barrel", "brent", "wti", "fuel", "pipeline"
        ] if k in text_lower),
        "geopolitical": sum(1 for k in [
            "war", "sanctions", "military", "conflict", "invasion", "missile",
            "nuclear", "nato", "troops", "election", "coup", "geopolitical",
            "border", "attack", "security"
        ] if k in text_lower),
        "trade": sum(1 for k in [
            "tariff", "trade war", "export", "import", "supply chain",
            "semiconductor", "chips", "wto", "trade deal", "trade deficit",
            "customs", "duties"
        ] if k in text_lower),
        "inflation": sum(1 for k in [
            "inflation", "cpi", "ppi", "price index", "consumer prices",
            "cost of living", "deflation", "stagflation", "purchasing power"
        ] if k in text_lower),
        "markets": sum(1 for k in [
            "stock", "equity", "shares", "earnings", "ipo", "recession",
            "gdp", "growth", "s&p", "nasdaq", "dow", "yield curve", "credit",
            "debt", "default", "bankruptcy"
        ] if k in text_lower),
    }
    best = max(scores, key=lambda k: scores[k])
    return best if scores[best] > 0 else "markets"


# ── Severity scoring ───────────────────────────────────────────────────────────

def infer_severity(text: str, category: str) -> int:
    """Use neural embedding severity scoring when available, else keyword bumps."""
    try:
        from services.embedder import score_severity, is_available
        if is_available():
            return score_severity(text, category)
    except Exception:
        pass
    return _keyword_severity(text, category)


def _keyword_severity(text: str, category: str) -> int:
    text_lower = text.lower()
    high = ["emergency", "crisis", "crash", "collapse", "surge", "plunge",
            "record high", "record low", "historic", "unprecedented", "war",
            "default", "recession", "major", "shock", "panic"]
    medium = ["significant", "sharp", "unexpected", "surprise", "miss",
              "beat expectations", "concern", "warning"]
    severity = 3.0
    for kw in high:
        if kw in text_lower:
            severity = min(5.0, severity + 1.0)
    for kw in medium:
        if kw in text_lower:
            severity = min(5.0, severity + 0.5)
    if category == "monetary_policy":
        severity = max(severity, 4.0)
    return round(min(5, max(1, severity)))
