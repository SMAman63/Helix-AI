from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.schemas.schemas import ChatMessage, ChatResponse
from app.agents.hcp_agent import HCPAgent

router = APIRouter()

@router.post("/", response_model=ChatResponse)
def chat(payload: ChatMessage, db: Session = Depends(get_db)):
    agent = HCPAgent(db=db)
    result = agent.run(
        message=payload.message,
        context=payload.context or {}
    )
    return ChatResponse(
        reply=result.get("reply", ""),
        interaction_data=result.get("interaction_data"),
        action_taken=result.get("action_taken"),
        suggestions=result.get("suggestions", [])
    )
