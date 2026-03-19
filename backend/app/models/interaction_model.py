from sqlalchemy import Column, Integer, String, DateTime, Text, Float, JSON
from sqlalchemy.sql import func
from app.database.db import Base

class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_name = Column(String(255), nullable=False)
    interaction_type = Column(String(100), default="Meeting")
    date = Column(String(20))
    time = Column(String(20))
    attendees = Column(Text, default="")
    topics_discussed = Column(Text, default="")
    materials_shared = Column(Text, default="")
    samples_distributed = Column(Text, default="")
    sentiment = Column(String(50), default="Neutral")
    sentiment_score = Column(Float, default=0.0)
    follow_up_action = Column(Text, default="")
    follow_up_date = Column(String(20), default="")
    next_steps = Column(Text, default="")
    raw_notes = Column(Text, default="")
    ai_summary = Column(Text, default="")
    tags = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class HCP(Base):
    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    specialty = Column(String(255), default="")
    hospital = Column(String(255), default="")
    email = Column(String(255), default="")
    phone = Column(String(50), default="")
    territory = Column(String(100), default="")
    tier = Column(String(20), default="Tier 2")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
