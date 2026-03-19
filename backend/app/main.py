from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import interactions, chat, hcps
from app.database.db import engine
from app.models import interaction_model

interaction_model.Base.metadata.create_all(bind=engine)

app = FastAPI(title="HCP CRM API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(interactions.router, prefix="/api/interactions", tags=["Interactions"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(hcps.router, prefix="/api/hcps", tags=["HCPs"])

@app.get("/")
def root():
    return {"message": "HCP CRM API Running"}
