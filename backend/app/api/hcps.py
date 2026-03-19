from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database.db import get_db
from app.schemas.schemas import HCPCreate, HCPResponse
from app.models.interaction_model import HCP

router = APIRouter()

@router.get("/", response_model=List[HCPResponse])
def list_hcps(db: Session = Depends(get_db)):
    return db.query(HCP).all()

@router.post("/", response_model=HCPResponse)
def create_hcp(data: HCPCreate, db: Session = Depends(get_db)):
    obj = HCP(**data.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

@router.get("/seed")
def seed_hcps(db: Session = Depends(get_db)):
    """Seed sample HCPs for demo purposes."""
    sample = [
        {"name": "Dr. Sarah Chen", "specialty": "Oncology", "hospital": "Metro Medical Center", "tier": "Tier 1"},
        {"name": "Dr. James Patel", "specialty": "Cardiology", "hospital": "City Heart Institute", "tier": "Tier 1"},
        {"name": "Dr. Maria Rodriguez", "specialty": "Neurology", "hospital": "Neuro Health Clinic", "tier": "Tier 2"},
        {"name": "Dr. Robert Kim", "specialty": "Internal Medicine", "hospital": "General Hospital", "tier": "Tier 2"},
        {"name": "Dr. Emily Nakamura", "specialty": "Endocrinology", "hospital": "Diabetes Care Center", "tier": "Tier 3"},
    ]
    created = []
    for s in sample:
        existing = db.query(HCP).filter(HCP.name == s["name"]).first()
        if not existing:
            obj = HCP(**s)
            db.add(obj)
            created.append(s["name"])
    db.commit()
    return {"seeded": created}
