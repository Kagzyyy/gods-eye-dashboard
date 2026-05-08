"""
News fetching service using NewsAPI.
Falls back to curated mock events if API key is unavailable.
"""

import httpx
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any
from config import get_settings
from services.geocoder import extract_location, infer_category, infer_severity

settings = get_settings()

MACRO_KEYWORDS = [
    "federal reserve interest rate",
    "OPEC oil production",
    "central bank policy",
    "inflation CPI",
    "GDP growth recession",
    "trade tariff sanctions",
    "bond yield treasury",
    "currency exchange rate",
    "stock market crash rally",
    "geopolitical conflict economy",
]

CREDIBLE_SOURCES = {
    "reuters.com": 5, "bloomberg.com": 5, "ft.com": 5,
    "wsj.com": 5, "economist.com": 4, "bbc.co.uk": 4,
    "cnbc.com": 4, "marketwatch.com": 3, "financial times": 5,
}


async def fetch_news_articles() -> List[Dict[str, Any]]:
    """Fetch macro news from NewsAPI. Returns normalized article dicts."""
    if not settings.NEWS_API_KEY:
        return get_fallback_articles()

    articles = []
    async with httpx.AsyncClient(timeout=15.0) as client:
        for keyword in MACRO_KEYWORDS[:5]:  # limit to 5 queries to save API calls
            try:
                resp = await client.get(
                    "https://newsapi.org/v2/everything",
                    params={
                        "q": keyword,
                        "language": "en",
                        "sortBy": "publishedAt",
                        "pageSize": 10,
                        "from": (datetime.utcnow() - timedelta(days=1)).strftime("%Y-%m-%d"),
                        "apiKey": settings.NEWS_API_KEY,
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    articles.extend(data.get("articles", []))
            except Exception:
                pass

    normalized = []
    seen_urls = set()
    for article in articles:
        url = article.get("url", "")
        if url in seen_urls:
            continue
        seen_urls.add(url)

        title = article.get("title", "") or ""
        description = article.get("description", "") or ""
        full_text = f"{title} {description}"

        lat, lng, location, region = extract_location(full_text)
        category = infer_category(full_text)
        severity = infer_severity(full_text, category)

        published_str = article.get("publishedAt", "")
        try:
            published_at = datetime.fromisoformat(published_str.replace("Z", "+00:00"))
        except Exception:
            published_at = datetime.utcnow()

        normalized.append({
            "id": str(uuid.uuid4()),
            "title": title[:200],
            "summary": description[:500] if description else title,
            "source_url": url,
            "source_name": (article.get("source") or {}).get("name", "Unknown"),
            "published_at": published_at,
            "category": category,
            "lat": lat,
            "lng": lng,
            "location_name": location,
            "severity": severity,
            "raw_article": full_text[:2000],
        })

    return normalized[:settings.MAX_NEWS_ARTICLES]


def get_fallback_articles() -> List[Dict[str, Any]]:
    """Return realistic demo articles when NewsAPI key is not configured."""
    now = datetime.utcnow()

    return [
        {
            "id": "demo-001",
            "title": "Federal Reserve Signals Pause in Rate Hike Cycle",
            "summary": "Fed Chair Jerome Powell indicated the central bank may pause its aggressive rate hiking cycle as inflation shows signs of cooling toward the 2% target.",
            "source_url": "https://example.com/fed-pause",
            "source_name": "Reuters",
            "published_at": now - timedelta(hours=2),
            "category": "monetary_policy",
            "lat": 38.8951, "lng": -77.0364,
            "location_name": "Washington D.C.",
            "severity": 5,
            "raw_article": "Federal Reserve interest rate pause inflation",
        },
        {
            "id": "demo-002",
            "title": "OPEC+ Agrees to Surprise 1.5M Barrel/Day Production Cut",
            "summary": "OPEC+ members led by Saudi Arabia and Russia announced an unexpected production cut of 1.5 million barrels per day, sending oil prices surging 4%.",
            "source_url": "https://example.com/opec-cut",
            "source_name": "Bloomberg",
            "published_at": now - timedelta(hours=5),
            "category": "energy",
            "lat": 24.6877, "lng": 46.7219,
            "location_name": "Riyadh",
            "severity": 4,
            "raw_article": "OPEC+ oil production cut Saudi Arabia",
        },
        {
            "id": "demo-003",
            "title": "China Q1 GDP Growth Misses Forecasts at 4.5%",
            "summary": "China's economy grew 4.5% in Q1, below the 5.0% forecast, raising concerns about weak domestic consumption and ongoing property sector stress.",
            "source_url": "https://example.com/china-gdp",
            "source_name": "Financial Times",
            "published_at": now - timedelta(hours=8),
            "category": "markets",
            "lat": 39.9042, "lng": 116.4074,
            "location_name": "Beijing",
            "severity": 4,
            "raw_article": "China GDP growth miss property sector",
        },
        {
            "id": "demo-004",
            "title": "Eurozone Inflation Rises to 3.2% Despite ECB Tightening",
            "summary": "Eurozone CPI climbed to 3.2% in March, above expectations, complicating the ECB's path toward rate cuts and putting pressure on the euro.",
            "source_url": "https://example.com/eurozone-cpi",
            "source_name": "Reuters",
            "published_at": now - timedelta(hours=12),
            "category": "inflation",
            "lat": 50.1109, "lng": 8.6821,
            "location_name": "Frankfurt",
            "severity": 3,
            "raw_article": "Eurozone ECB inflation CPI rate",
        },
        {
            "id": "demo-005",
            "title": "Bank of Japan Ends Eight Years of Negative Interest Rate Policy",
            "summary": "In a historic policy shift, the Bank of Japan raised rates for the first time since 2007, ending its negative interest rate experiment and signaling confidence in Japan's inflation recovery.",
            "source_url": "https://example.com/boj-rates",
            "source_name": "Bloomberg",
            "published_at": now - timedelta(hours=16),
            "category": "monetary_policy",
            "lat": 35.6762, "lng": 139.6503,
            "location_name": "Tokyo",
            "severity": 5,
            "raw_article": "Bank of Japan BOJ negative interest rate policy end",
        },
        {
            "id": "demo-006",
            "title": "US Imposes 100% Tariffs on Chinese Electric Vehicles",
            "summary": "The Biden administration announced sweeping tariffs targeting Chinese EVs, semiconductors and solar panels, escalating trade tensions ahead of the election.",
            "source_url": "https://example.com/us-china-tariffs",
            "source_name": "WSJ",
            "published_at": now - timedelta(hours=20),
            "category": "trade",
            "lat": 38.8951, "lng": -77.0364,
            "location_name": "Washington D.C.",
            "severity": 4,
            "raw_article": "US China tariff trade war EV semiconductors",
        },
        {
            "id": "demo-007",
            "title": "UK Gilt Yields Spike as Stagflation Fears Return",
            "summary": "UK 10-year gilt yields surged to 4.7% after hotter-than-expected wage growth data, raising fears of a stagflationary environment for the Bank of England.",
            "source_url": "https://example.com/uk-gilts",
            "source_name": "FT",
            "published_at": now - timedelta(hours=24),
            "category": "monetary_policy",
            "lat": 51.5074, "lng": -0.1278,
            "location_name": "London",
            "severity": 4,
            "raw_article": "UK Bank of England gilt yield stagflation inflation",
        },
        {
            "id": "demo-008",
            "title": "India's Sensex Hits Record as RBI Holds Rates Steady",
            "summary": "Indian equities surged to an all-time high after the Reserve Bank of India held rates steady and upgraded the country's growth outlook to 7.2% for FY2025.",
            "source_url": "https://example.com/india-sensex",
            "source_name": "Reuters",
            "published_at": now - timedelta(hours=28),
            "category": "markets",
            "lat": 19.0760, "lng": 72.8777,
            "location_name": "Mumbai",
            "severity": 3,
            "raw_article": "India RBI Sensex record high rate hold growth",
        },
        {
            "id": "demo-009",
            "title": "Brent Crude Breaks $100 as Middle East Tensions Escalate",
            "summary": "Brent crude oil surpassed $100 per barrel for the first time in two years as Iran-linked attacks on Red Sea shipping lanes disrupted global supply chains.",
            "source_url": "https://example.com/brent-crude",
            "source_name": "Bloomberg",
            "published_at": now - timedelta(hours=32),
            "category": "geopolitical",
            "lat": 35.6892, "lng": 51.3890,
            "location_name": "Tehran",
            "severity": 5,
            "raw_article": "Iran Middle East oil shipping Red Sea attack",
        },
        {
            "id": "demo-010",
            "title": "Taiwan Semiconductor Warns of AI Chip Supply Shortage",
            "summary": "TSMC CEO warned global AI chip supply could face critical constraints through 2026, as demand from hyperscalers outpaces advanced node production capacity.",
            "source_url": "https://example.com/tsmc-shortage",
            "source_name": "Bloomberg",
            "published_at": now - timedelta(hours=36),
            "category": "trade",
            "lat": 25.0330, "lng": 121.5654,
            "location_name": "Taipei",
            "severity": 4,
            "raw_article": "Taiwan TSMC semiconductor AI chip shortage supply",
        },
        {
            "id": "demo-011",
            "title": "Russia Redirects Gas Flows to China as European Demand Falls",
            "summary": "Gazprom announced a 40% increase in natural gas exports to China via Power of Siberia pipeline as European buyers continue post-sanctions diversification.",
            "source_url": "https://example.com/russia-gas",
            "source_name": "Reuters",
            "published_at": now - timedelta(hours=40),
            "category": "energy",
            "lat": 55.7558, "lng": 37.6173,
            "location_name": "Moscow",
            "severity": 3,
            "raw_article": "Russia gas energy China Europe sanctions pipeline",
        },
        {
            "id": "demo-012",
            "title": "Brazil's Real Hits 5-Year Low on Fiscal Deficit Concerns",
            "summary": "The Brazilian real weakened past 5.3 per dollar amid growing concerns about the government's fiscal framework and rising public debt trajectory.",
            "source_url": "https://example.com/brazil-real",
            "source_name": "Reuters",
            "published_at": now - timedelta(hours=44),
            "category": "markets",
            "lat": -23.5558, "lng": -46.6396,
            "location_name": "São Paulo",
            "severity": 3,
            "raw_article": "Brazil real currency fiscal deficit debt",
        },
        {
            "id": "demo-013",
            "title": "Singapore MAS Tightens Monetary Policy Amid Inflation",
            "summary": "The Monetary Authority of Singapore re-centered its exchange rate band upward for the third consecutive time to combat persistent core inflation.",
            "source_url": "https://example.com/singapore-mas",
            "source_name": "Bloomberg",
            "published_at": now - timedelta(hours=48),
            "category": "monetary_policy",
            "lat": 1.3521, "lng": 103.8198,
            "location_name": "Singapore",
            "severity": 3,
            "raw_article": "Singapore MAS monetary policy exchange rate inflation",
        },
        {
            "id": "demo-014",
            "title": "IMF Cuts Global Growth Forecast to 2.8%, Cites Fragmentation",
            "summary": "The IMF lowered its world growth forecast by 0.3pp to 2.8%, warning that geopolitical fragmentation and high debt are creating persistent headwinds.",
            "source_url": "https://example.com/imf-forecast",
            "source_name": "FT",
            "published_at": now - timedelta(hours=52),
            "category": "markets",
            "lat": 38.8951, "lng": -77.0364,
            "location_name": "Washington D.C.",
            "severity": 4,
            "raw_article": "IMF global growth forecast cut fragmentation debt",
        },
        {
            "id": "demo-015",
            "title": "South Korea Semiconductor Exports Surge 35% on AI Boom",
            "summary": "South Korea's chip exports rose 35% year-over-year driven by HBM memory demand from AI data centers, boosting the won and lifting the KOSPI index.",
            "source_url": "https://example.com/korea-chips",
            "source_name": "Reuters",
            "published_at": now - timedelta(hours=56),
            "category": "trade",
            "lat": 37.5665, "lng": 126.9780,
            "location_name": "Seoul",
            "severity": 3,
            "raw_article": "South Korea semiconductor exports AI HBM memory KOSPI",
        },
    ]
