from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class InteractionBase(BaseModel):
    hcp_name: str
    interaction_type: Optional[str] = "Meeting"
    date: Optional[str] = None
    time: Optional[str] = None
    attendees: Optional[str] = ""
    topics_discussed: Optional[str] = ""
    materials_shared: Optional[str] = ""
    samples_distributed: Optional[str] = ""
    sentiment: Optional[str] = "Neutral"
    sentiment_score: Optional[float] = 0.0
    follow_up_action: Optional[str] = ""
    follow_up_date: Optional[str] = ""
    next_steps: Optional[str] = ""
    raw_notes: Optional[str] = ""
    ai_summary: Optional[str] = ""
    tags: Optional[List[str]] = []

class InteractionCreate(InteractionBase):
    pass

class InteractionUpdate(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    date: Optional[str] = None
    time: Optional[str] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    materials_shared: Optional[str] = None
    samples_distributed: Optional[str] = None
    sentiment: Optional[str] = None
    sentiment_score: Optional[float] = None
    follow_up_action: Optional[str] = None
    follow_up_date: Optional[str] = None
    next_steps: Optional[str] = None
    raw_notes: Optional[str] = None
    ai_summary: Optional[str] = None
    tags: Optional[List[str]] = None

class InteractionResponse(InteractionBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = "default"
    context: Optional[dict] = {}

class ChatResponse(BaseModel):
    reply: str
    interaction_data: Optional[dict] = None
    action_taken: Optional[str] = None
    suggestions: Optional[List[str]] = []

class HCPBase(BaseModel):
    name: str
    specialty: Optional[str] = ""
    hospital: Optional[str] = ""
    email: Optional[str] = ""
    phone: Optional[str] = ""
    territory: Optional[str] = ""
    tier: Optional[str] = "Tier 2"

class HCPCreate(HCPBase):
    pass

class HCPResponse(HCPBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
