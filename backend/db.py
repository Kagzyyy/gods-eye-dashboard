import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Integer, Boolean, DateTime, Text, JSON
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from config import get_settings

settings = get_settings()

engine = create_async_engine(settings.DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class GeoEvent(Base):
    __tablename__ = "geo_events"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, nullable=False)
    summary = Column(Text)
    source_url = Column(String)
    source_name = Column(String)
    published_at = Column(DateTime, default=datetime.utcnow)
    fetched_at = Column(DateTime, default=datetime.utcnow)
    category = Column(String, default="markets")
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    location_name = Column(String)
    severity = Column(Integer, default=3)
    is_analyzed = Column(Boolean, default=False)
    raw_article = Column(Text)


class EventAnalysis(Base):
    __tablename__ = "event_analyses"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    event_id = Column(String, nullable=False, index=True)
    analyzed_at = Column(DateTime, default=datetime.utcnow)
    claude_model = Column(String)
    consequences_1d = Column(JSON)
    consequences_3d = Column(JSON)
    consequences_7d = Column(JSON)
    affected_markets = Column(JSON)
    related_themes = Column(JSON)
    connected_regions = Column(JSON)
    overall_confidence = Column(Float, default=0.5)
    sentiment = Column(String, default="neutral")
    raw_claude_response = Column(Text)


class EventArc(Base):
    __tablename__ = "event_arcs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    source_event_id = Column(String, nullable=False, index=True)
    target_event_id = Column(String, nullable=False, index=True)
    relationship_type = Column(String, default="correlated")
    strength = Column(Float, default=0.5)
    label = Column(String)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
