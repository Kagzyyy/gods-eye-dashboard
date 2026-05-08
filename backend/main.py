"""
God's Eye Macroeconomic Intelligence Dashboard — Backend API
"""

import asyncio
import uuid
from contextlib import asynccontextmanager
from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, Depends, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from config import get_settings
from db import init_db, get_db, GeoEvent, EventAnalysis, EventArc
from schemas import (
    GeoEventResponse, ArcResponse, EventAnalysisResponse,
    RefreshResponse, HealthResponse, ConsequencePrediction, MarketImpact,
)
from services.news_fetcher import fetch_news_articles
from services.claude_analyzer import analyze_event
from services.event_graph import build_arcs

settings = get_settings()

# ─── In-memory state ────────────────────────────────────────────────────────
_last_refresh: Optional[datetime] = None
_refresh_lock = asyncio.Lock()


# ─── Pipeline ────────────────────────────────────────────────────────────────

async def run_pipeline(db: AsyncSession):
    global _last_refresh
    async with _refresh_lock:
        articles = await fetch_news_articles()

        # Delete old arcs (rebuild from scratch each refresh)
        await db.execute(delete(EventArc))

        # Upsert events
        new_events = []
        for article in articles:
            existing = await db.execute(
                select(GeoEvent).where(GeoEvent.id == article["id"])
            )
            if existing.scalars().first() is None:
                event = GeoEvent(
                    id=article["id"],
                    title=article["title"],
                    summary=article.get("summary"),
                    source_url=article.get("source_url"),
                    source_name=article.get("source_name"),
                    published_at=article.get("published_at", datetime.utcnow()),
                    category=article.get("category", "markets"),
                    lat=article["lat"],
                    lng=article["lng"],
                    location_name=article.get("location_name"),
                    severity=article.get("severity", 3),
                    raw_article=article.get("raw_article", ""),
                )
                db.add(event)
                new_events.append(article)

        await db.commit()

        # Analyze new events (with concurrency limit)
        sem = asyncio.Semaphore(3)

        async def analyze_with_sem(event_data):
            async with sem:
                result = await analyze_event(event_data)
                if result:
                    # Remove existing analysis for this event
                    await db.execute(
                        delete(EventAnalysis).where(EventAnalysis.event_id == event_data["id"])
                    )
                    analysis = EventAnalysis(
                        id=str(uuid.uuid4()),
                        event_id=event_data["id"],
                        claude_model="claude-sonnet-4-6",
                        consequences_1d=result.get("consequences_1d", []),
                        consequences_3d=result.get("consequences_3d", []),
                        consequences_7d=result.get("consequences_7d", []),
                        affected_markets=result.get("affected_markets", []),
                        related_themes=result.get("related_themes", []),
                        connected_regions=result.get("connected_regions", []),
                        overall_confidence=result.get("overall_confidence", 0.5),
                        sentiment=result.get("sentiment", "neutral"),
                    )
                    db.add(analysis)
                    # Mark event as analyzed
                    ev = await db.get(GeoEvent, event_data["id"])
                    if ev:
                        ev.is_analyzed = True
                    await db.commit()

        if new_events:
            await asyncio.gather(*[analyze_with_sem(ev) for ev in new_events])

        # Rebuild arcs from all current events
        all_events_result = await db.execute(select(GeoEvent))
        all_events = all_events_result.scalars().all()
        event_dicts = [
            {
                "id": e.id, "category": e.category,
                "lat": e.lat, "lng": e.lng,
                "severity": e.severity, "region": e.location_name or "Global",
            }
            for e in all_events
        ]
        arcs = build_arcs(event_dicts)
        for arc in arcs:
            db.add(EventArc(
                id=arc["id"],
                source_event_id=arc["source_event_id"],
                target_event_id=arc["target_event_id"],
                relationship_type=arc["relationship_type"],
                strength=arc["strength"],
                label=arc["category"],
            ))
        await db.commit()

        _last_refresh = datetime.utcnow()
        return len(new_events), len([e for e in new_events if True])


# ─── Lifespan ────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    # Run initial pipeline on startup
    async with AsyncSession(bind=None) as _:
        pass
    from db import AsyncSessionLocal
    async with AsyncSessionLocal() as db:
        try:
            await run_pipeline(db)
        except Exception as e:
            print(f"Initial pipeline error: {e}")
    yield


app = FastAPI(
    title="God's Eye — Macroeconomic Intelligence API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Routes ──────────────────────────────────────────────────────────────────

@app.get("/api/health", response_model=HealthResponse)
async def health(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(GeoEvent))
    count = len(result.scalars().all())

    # Report which ML services are active
    ml_services: dict = {}
    try:
        from services.embedder import is_available as emb_ok
        ml_services["sentence_transformers"] = emb_ok()
    except Exception:
        ml_services["sentence_transformers"] = False
    try:
        from services.finbert_sentiment import is_available as fb_ok
        ml_services["finbert"] = fb_ok()
    except Exception:
        ml_services["finbert"] = False
    try:
        from services.vector_store import is_available as vs_ok, count as vs_count
        ml_services["chromadb"] = vs_ok()
        ml_services["vector_store_docs"] = vs_count() if vs_ok() else 0
    except Exception:
        ml_services["chromadb"] = False
    try:
        from services.market_regime import is_available as mr_ok
        ml_services["yfinance"] = mr_ok()
    except Exception:
        ml_services["yfinance"] = False

    return HealthResponse(
        status="ok",
        last_refresh=_last_refresh.isoformat() if _last_refresh else None,
        event_count=count,
        backend_mode="live" if settings.ANTHROPIC_API_KEY else "demo",
        ml_services=ml_services,
    )


@app.get("/api/events", response_model=List[GeoEventResponse])
async def get_events(
    category: Optional[str] = None,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
):
    query = select(GeoEvent)
    if category:
        query = query.where(GeoEvent.category == category)
    query = query.order_by(GeoEvent.published_at.desc()).limit(limit)
    result = await db.execute(query)
    events = result.scalars().all()

    responses = []
    for event in events:
        analysis_result = await db.execute(
            select(EventAnalysis).where(EventAnalysis.event_id == event.id)
        )
        analysis = analysis_result.scalars().first()
        analysis_resp = None
        if analysis:
            analysis_resp = EventAnalysisResponse(
                id=analysis.id,
                event_id=analysis.event_id,
                analyzed_at=analysis.analyzed_at.isoformat(),
                consequences_1d=[ConsequencePrediction(**c) for c in (analysis.consequences_1d or [])],
                consequences_3d=[ConsequencePrediction(**c) for c in (analysis.consequences_3d or [])],
                consequences_7d=[ConsequencePrediction(**c) for c in (analysis.consequences_7d or [])],
                affected_markets=[MarketImpact(**m) for m in (analysis.affected_markets or [])],
                related_themes=analysis.related_themes or [],
                connected_regions=analysis.connected_regions or [],
                overall_confidence=analysis.overall_confidence or 0.5,
                sentiment=analysis.sentiment or "neutral",
            )

        responses.append(GeoEventResponse(
            id=event.id,
            title=event.title,
            summary=event.summary,
            source_url=event.source_url,
            source_name=event.source_name,
            published_at=event.published_at.isoformat(),
            category=event.category,
            lat=event.lat,
            lng=event.lng,
            location_name=event.location_name,
            severity=event.severity,
            is_analyzed=event.is_analyzed,
            analysis=analysis_resp,
        ))

    return responses


@app.get("/api/arcs", response_model=List[ArcResponse])
async def get_arcs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(EventArc))
    arcs = result.scalars().all()

    # Look up coordinates for each arc
    responses = []
    for arc in arcs:
        src = await db.get(GeoEvent, arc.source_event_id)
        tgt = await db.get(GeoEvent, arc.target_event_id)
        if not src or not tgt:
            continue
        responses.append(ArcResponse(
            id=arc.id,
            source_event_id=arc.source_event_id,
            target_event_id=arc.target_event_id,
            source_lat=src.lat,
            source_lng=src.lng,
            target_lat=tgt.lat,
            target_lng=tgt.lng,
            relationship_type=arc.relationship_type or "correlated",
            strength=arc.strength or 0.5,
            category=arc.label or "markets",
        ))
    return responses


@app.post("/api/refresh", response_model=RefreshResponse)
async def refresh(background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    if _refresh_lock.locked():
        return RefreshResponse(status="running", events_fetched=0, events_analyzed=0, message="Refresh already in progress")

    fetched, analyzed = await run_pipeline(db)
    return RefreshResponse(
        status="complete",
        events_fetched=fetched,
        events_analyzed=analyzed,
        message=f"Fetched {fetched} new events, analyzed {analyzed}",
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
