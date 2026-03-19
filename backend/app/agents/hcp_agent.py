"""
LangGraph AI Agent for HCP CRM
Tools:
1. log_interaction      - Parse & store new HCP interaction
2. edit_interaction     - Modify existing logged interaction
3. analyze_sentiment    - Analyze HCP sentiment from notes
4. suggest_follow_up    - Generate follow-up recommendations
5. summarize_interaction - Summarize verbose notes into structured form
"""

import os
import json
import re
from datetime import datetime, timedelta
from typing import Optional, TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, BaseMessage
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from sqlalchemy.orm import Session
import operator

# ── LLM Setup ────────────────────────────────────────────────────────────────
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
PRIMARY_MODEL = "llama-3.3-70b-versatile"
FALLBACK_MODEL = "llama-3.3-70b-versatile"


def get_llm(model: str = PRIMARY_MODEL):
    return ChatGroq(
        api_key=GROQ_API_KEY,
        model=model,
        temperature=0.1,
    )


# ── Agent State ───────────────────────────────────────────────────────────────
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], operator.add]
    interaction_data: dict
    action: str
    db_session: object
    result: dict


# ── Tool 1: Log Interaction ───────────────────────────────────────────────────
def log_interaction_tool(
    db: Session,
    raw_text: str,
    explicit_fields: Optional[dict] = None
) -> dict:
    """
    Tool 1 – Log Interaction
    Uses the LLM to extract structured fields from free-text notes,
    then persists the interaction to the database.
    """
    llm = get_llm()

    current_date = datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.now().strftime("%H:%M")

    extraction_prompt = f"""You are a CRM data extraction agent for a pharmaceutical company.
Extract structured data from the following interaction note.

Input: "{raw_text}"
Current Date: {current_date}
Current Time: {current_time}

Return ONLY valid JSON with these fields:
{{
  "hcp_name": "...",
  "interaction_type": "Meeting|Call|Email|Conference|Demo",
  "date": "YYYY-MM-DD or empty",
  "topics_discussed": "...",
  "materials_shared": "...",
  "samples_distributed": "...",
  "sentiment": "Positive|Neutral|Negative",
  "sentiment_score": 0.0 to 1.0 where 1.0 = very positive,
  "follow_up_action": "...",
  "next_steps": "...",
  "ai_summary": "one-sentence summary",
  "tags": ["tag1", "tag2"]
}}
"""
    try:
        response = llm.invoke([HumanMessage(content=extraction_prompt)])
        content = response.content.strip()
        # Strip markdown fences more aggressively
        content = content.replace("```json", "").replace("```", "").strip()
        extracted = json.loads(content)
        print(f"[DEBUG] Successfully extracted JSON for HCP: {extracted.get('hcp_name')}", flush=True)
    except json.JSONDecodeError as je:
        print(f"[ERROR] JSON Decode Error: {je}", flush=True)
        print(f"[ERROR] Raw content was: {content}", flush=True)
        extracted = None 
    except Exception as e:
        print(f"[ERROR] Unexpected error during LLM invocation/extraction: {str(e)}", flush=True)
        extracted = None
        
    if not extracted:
        extracted = {
            "hcp_name": "Unknown",
            "topics_discussed": raw_text,
            "sentiment": "Neutral",
            "sentiment_score": 0.5,
            "ai_summary": raw_text[:120],
            "tags": [],
        }

    # Remove empty string values so setdefault triggers
    extracted = {k: v for k, v in extracted.items() if v is not None and str(v).strip() != ""}

    # Merge explicit form fields (higher priority)
    if explicit_fields:
        extracted.update({k: v for k, v in explicit_fields.items() if v})

    # Set defaults
    extracted.setdefault("date", datetime.now().strftime("%Y-%m-%d"))
    extracted.setdefault("time", datetime.now().strftime("%H:%M"))
    extracted.setdefault("interaction_type", "Meeting")
    extracted.setdefault("attendees", "")
    extracted.setdefault("materials_shared", "")
    extracted.setdefault("samples_distributed", "")
    extracted.setdefault("follow_up_action", "")
    extracted.setdefault("follow_up_date", "")
    extracted.setdefault("next_steps", "")
    extracted.setdefault("raw_notes", raw_text)
    extracted.setdefault("tags", [])

    # Validation: hcp_name is required for the database
    if not extracted.get("hcp_name"):
        return {
            "success": False,
            "message": "⚠️ I couldn't identify the HCP name in your message. Could you please specify who you met with?",
            "extracted_data": extracted
        }

    # Persist
    from app.models.interaction_model import Interaction
    interaction = Interaction(**{k: v for k, v in extracted.items()
                                 if hasattr(Interaction, k)})
    db.add(interaction)
    db.commit()
    db.refresh(interaction)

    return {
        "success": True,
        "interaction_id": interaction.id,
        "extracted_data": extracted,
        "message": f"🗂️ Interaction with {interaction.hcp_name} logged successfully (ID: {interaction.id})"
    }


# ── Tool 2: Edit Interaction ──────────────────────────────────────────────────
def edit_interaction_tool(
    db: Session,
    interaction_id: int,
    updates: dict,
    edit_note: Optional[str] = None
) -> dict:
    """
    Tool 2 – Edit Interaction
    Allows modification of any field in a previously logged interaction.
    If edit_note is provided, the LLM re-extracts fields to merge.
    """
    from app.models.interaction_model import Interaction

    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        return {"success": False, "message": f"Interaction ID {interaction_id} not found."}

    # If natural language edit note is provided, extract updates from it
    if edit_note:
        llm = get_llm()
        prompt = f"""Given the existing CRM interaction and an edit note, extract only the fields to UPDATE.
        
Existing interaction: HCP={interaction.hcp_name}, Type={interaction.interaction_type}, Topics={interaction.topics_discussed}
Edit note: "{edit_note}"

Return ONLY valid JSON with only the fields that should be changed.
Use exact lowercase keys: hcp_name, interaction_type, date, time, topics_discussed, materials_shared, samples_distributed, sentiment, sentiment_score, follow_up_action, follow_up_date, next_steps."""
        try:
            response = llm.invoke([HumanMessage(content=prompt)])
            content = response.content.strip()
            content = content.replace("```json", "").replace("```", "").strip()
            ai_updates = json.loads(content)
            
            # Sanitize keys: lowercase and replace spaces with underscores
            ai_updates = {k.lower().replace(" ", "_"): v for k, v in ai_updates.items()}
            
            updates = {**ai_updates, **updates}  # explicit updates take priority
        except Exception:
            pass

    # Apply updates
    for field, value in updates.items():
        if hasattr(interaction, field) and value is not None:
            setattr(interaction, field, value)

    db.commit()
    db.refresh(interaction)

    return {
        "success": True,
        "interaction_id": interaction_id,
        "updated_fields": list(updates.keys()),
        "message": f"✏️ Interaction {interaction_id} updated successfully. Changed: {', '.join(updates.keys())}"
    }


# ── Tool 3: Analyze Sentiment ─────────────────────────────────────────────────
def analyze_sentiment_tool(
    db: Session,
    text: str,
    interaction_id: Optional[int] = None
) -> dict:
    """
    Tool 3 – Analyze Sentiment
    Analyzes HCP sentiment from interaction notes and optionally updates the record.
    Provides actionable sales intelligence.
    """
    from app.models.interaction_model import Interaction
    
    analysis_context = text
    if interaction_id:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if interaction:
            analysis_context = f"""
HCP: {interaction.hcp_name}
Type: {interaction.interaction_type}
Topics: {interaction.topics_discussed}
Current Sentiment: {interaction.sentiment}
Notes: {interaction.raw_notes}
User Request: {text}
"""

    llm = get_llm(FALLBACK_MODEL)

    prompt = f"""You are a pharmaceutical sales sentiment analyst.
Analyze the following HCP interaction context for:
1. Overall sentiment (Positive/Neutral/Negative)
2. Sentiment score (0.0=very negative, 0.5=neutral, 1.0=very positive)
3. Key emotional indicators
4. Prescribing intent signals
5. Objections or concerns raised

Context: "{analysis_context}"

Return ONLY valid JSON:
{{
  "sentiment": "Positive|Neutral|Negative",
  "sentiment_score": 0.0-1.0,
  "emotional_indicators": ["..."],
  "prescribing_intent": "High|Medium|Low|Unknown",
  "objections": ["..."],
  "positive_signals": ["..."],
  "recommended_approach": "..."
}}"""

    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        content = response.content.strip()
        content = content.replace("```json", "").replace("```", "").strip()
        analysis = json.loads(content)
    except Exception:
        analysis = {
            "sentiment": "Neutral",
            "sentiment_score": 0.5,
            "emotional_indicators": [],
            "prescribing_intent": "Unknown",
            "objections": [],
            "positive_signals": [],
            "recommended_approach": "Continue standard engagement"
        }

    # Update DB record if ID provided
    if interaction_id:
        from app.models.interaction_model import Interaction
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if interaction:
            interaction.sentiment = analysis.get("sentiment", "Neutral")
            interaction.sentiment_score = analysis.get("sentiment_score", 0.5)
            db.commit()

    return {
        "success": True,
        "analysis": analysis,
        "message": f"🎯 Sentiment: {analysis.get('sentiment')} (score: {analysis.get('sentiment_score', 0.5):.2f}). Prescribing intent: {analysis.get('prescribing_intent')}"
    }


# ── Tool 4: Suggest Follow-up ─────────────────────────────────────────────────
def suggest_follow_up_tool(
    db: Session,
    interaction_id: Optional[int] = None,
    hcp_name: Optional[str] = None,
    context: Optional[str] = None
) -> dict:
    """
    Tool 4 – Suggest Follow-up
    Analyzes interaction history and generates personalized follow-up recommendations,
    scheduling suggestions, and next-best-action plans.
    """
    from app.models.interaction_model import Interaction

    interaction_context = context or ""

    # Load interaction from DB for richer context
    if interaction_id:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if interaction:
            interaction_context = f"""
HCP: {interaction.hcp_name}
Type: {interaction.interaction_type}
Topics: {interaction.topics_discussed}
Materials: {interaction.materials_shared}
Sentiment: {interaction.sentiment}
Notes: {interaction.raw_notes}
{context or ''}
"""
            hcp_name = hcp_name or interaction.hcp_name

    llm = get_llm(FALLBACK_MODEL)
    prompt = f"""You are a pharmaceutical sales coach generating follow-up strategy.

Interaction context:
{interaction_context}

Generate a structured follow-up plan. Return ONLY valid JSON:
{{
  "recommended_action": "specific next action",
  "timing": "e.g., Within 48 hours / Next week",
  "suggested_date": "YYYY-MM-DD",
  "channel": "Email|Phone|In-person|Webinar",
  "key_talking_points": ["...", "..."],
  "materials_to_share": ["...", "..."],
  "goal": "what to achieve in next interaction",
  "priority": "High|Medium|Low"
}}"""

    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        content = response.content.strip()
        content = content.replace("```json", "").replace("```", "").strip()
        plan = json.loads(content)
    except Exception:
        plan = {
            "recommended_action": "Schedule a follow-up meeting",
            "timing": "Within 1 week",
            "suggested_date": (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d"),
            "channel": "Email",
            "key_talking_points": ["Product efficacy data", "Patient outcomes"],
            "materials_to_share": ["Product brochure", "Clinical study"],
            "goal": "Advance the sales conversation",
            "priority": "Medium"
        }

    # Update DB record with follow-up suggestion
    if interaction_id:
        from app.models.interaction_model import Interaction
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if interaction:
            interaction.follow_up_action = plan.get("recommended_action", "")
            interaction.follow_up_date = plan.get("suggested_date", "")
            interaction.next_steps = "; ".join(plan.get("key_talking_points", []))
            db.commit()

    return {
        "success": True,
        "follow_up_plan": plan,
        "message": f"📅 Follow-up: {plan.get('recommended_action')} via {plan.get('channel')} by {plan.get('suggested_date')} (Priority: {plan.get('priority')})"
    }


# ── Tool 5: Summarize Interaction ─────────────────────────────────────────────
def summarize_interaction_tool(
    db: Session,
    text: str,
    interaction_id: Optional[int] = None,
    style: str = "concise"
) -> dict:
    """
    Tool 5 – Summarize Interaction
    Converts verbose interaction notes into structured, CRM-ready summaries.
    Supports concise (1-2 sentences) and detailed styles.
    """
    from app.models.interaction_model import Interaction

    summary_context = text
    if interaction_id:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if interaction:
            summary_context = f"""
HCP: {interaction.hcp_name}
Type: {interaction.interaction_type}
Topics: {interaction.topics_discussed}
Notes: {interaction.raw_notes}
User Request: {text}
"""

    llm = get_llm()

    if style == "detailed":
        instruction = "Write a detailed 3-5 sentence professional summary"
    else:
        instruction = "Write a concise 1-2 sentence professional summary"

    prompt = f"""You are a CRM data specialist for a pharmaceutical company.
{instruction} of the following HCP interaction for a sales manager report.

Interaction notes: "{text}"

Return ONLY valid JSON:
{{
  "short_summary": "1 sentence overview",
  "detailed_summary": "2-3 sentence professional summary",
  "key_outcomes": ["outcome 1", "outcome 2"],
  "action_items": ["item 1", "item 2"],
  "products_mentioned": ["product 1"],
  "meeting_outcome": "Successful|Needs Follow-up|Unsuccessful|Informational"
}}"""

    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        content = response.content.strip()
        content = content.replace("```json", "").replace("```", "").strip()
        summary = json.loads(content)
    except Exception:
        summary = {
            "short_summary": text[:100] + "..." if len(text) > 100 else text,
            "detailed_summary": text,
            "key_outcomes": [],
            "action_items": [],
            "products_mentioned": [],
            "meeting_outcome": "Informational"
        }

    # Update DB record
    if interaction_id:
        from app.models.interaction_model import Interaction
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if interaction:
            interaction.ai_summary = summary.get("detailed_summary", "")
            db.commit()

    return {
        "success": True,
        "summary": summary,
        "message": f"📝 Summary: {summary.get('short_summary', '')}"
    }


# ── LangGraph Orchestrator ────────────────────────────────────────────────────
class HCPAgent:
    """
    LangGraph-based conversational agent that routes user messages to the
    appropriate tool based on intent classification.
    """

    def __init__(self, db: Session):
        self.db = db
        self.llm = get_llm(FALLBACK_MODEL)

    def classify_intent(self, message: str, context: dict) -> str:
        """Classify user intent to determine which tool to invoke."""
        prompt = f"""Classify the intent of this CRM message. Reply with ONLY one word.

Message: "{message}"
Context: {json.dumps(context)}

Intents:
- LOG: User wants to log/record a new HCP interaction
- EDIT: User wants to modify/update an existing interaction  
- SENTIMENT: User wants sentiment analysis
- FOLLOWUP: User wants follow-up recommendations or scheduling
- SUMMARIZE: User wants a summary of notes
- QUERY: User asking a question or seeking information
- GREETING: General greeting or chitchat

Reply with ONLY the intent word."""

        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            intent = response.content.strip().upper().split()[0]
            valid = {"LOG", "EDIT", "SENTIMENT", "FOLLOWUP", "SUMMARIZE", "QUERY", "GREETING"}
            return intent if intent in valid else "QUERY"
        except Exception:
            return "QUERY"

    def _get_active_interaction_id(self, context: dict) -> int:
        interaction_id = context.get("interaction_id")
        if not interaction_id:
            from app.models.interaction_model import Interaction
            latest = self.db.query(Interaction).order_by(Interaction.id.desc()).first()
            if latest:
                return latest.id
        return interaction_id or 1

    def run(self, message: str, context: dict = {}) -> dict:
        """Main agent entry point - routes to appropriate tool."""
        intent = self.classify_intent(message, context)
        result = {}
        reply = ""

        if intent == "LOG":
            result = log_interaction_tool(
                db=self.db,
                raw_text=message,
                explicit_fields=context.get("form_data")
            )
            reply = result.get("message", "Interaction logged.")
            
            if not result.get("success", True):
                return {
                    "reply": reply,
                    "interaction_data": result.get("extracted_data", {}),
                    "action_taken": "log_interaction",
                    "suggestions": ["Could you specify the name of the Dr or HCP?"]
                }

            interaction_data = result.get("extracted_data", {})
            interaction_id = result.get("interaction_id")
            interaction_data["id"] = interaction_id

            # Auto-generate summary
            summarize_interaction_tool(
                db=self.db,
                text=message,
                interaction_id=interaction_id
            )

            suggestions = [
                "Would you like me to suggest a follow-up action?",
                "Shall I analyze the sentiment of this interaction?",
                "Want me to create a detailed summary for your manager?"
            ]
            return {
                "reply": reply,
                "interaction_data": interaction_data,
                "action_taken": "log_interaction",
                "suggestions": suggestions
            }

        elif intent == "EDIT":
            interaction_id = self._get_active_interaction_id(context)
            updates = context.get("updates", {})
            result = edit_interaction_tool(
                db=self.db,
                interaction_id=interaction_id,
                updates=updates,
                edit_note=message
            )
            reply = result.get("message", "Interaction updated.")
            
            # Fetch the updated interaction to send back to the frontend
            from app.models.interaction_model import Interaction
            updated_interaction = self.db.query(Interaction).filter(Interaction.id == interaction_id).first()
            interaction_data = {c.name: getattr(updated_interaction, c.name) for c in updated_interaction.__table__.columns} if updated_interaction else {"id": interaction_id}
            
            return {
                "reply": reply,
                "interaction_data": interaction_data,
                "action_taken": "edit_interaction",
                "suggestions": ["Would you like to re-analyze the sentiment?"]
            }

        elif intent == "SENTIMENT":
            interaction_id = self._get_active_interaction_id(context)
            result = analyze_sentiment_tool(
                db=self.db,
                text=message,
                interaction_id=interaction_id
            )
            analysis = result.get("analysis", {})
            reply = result.get("message", "Sentiment analyzed.")
            
            # Merge with updated interaction to update the form
            interaction_data = analysis
            if interaction_id:
                from app.models.interaction_model import Interaction
                db_record = self.db.query(Interaction).filter(Interaction.id == interaction_id).first()
                if db_record:
                    interaction_data = {c.name: getattr(db_record, c.name) for c in db_record.__table__.columns}
                    interaction_data.update(analysis)

            return {
                "reply": reply,
                "interaction_data": interaction_data,
                "action_taken": "analyze_sentiment",
                "suggestions": [
                    "Would you like follow-up recommendations based on this sentiment?",
                    "Shall I log this as a new interaction?"
                ]
            }

        elif intent == "FOLLOWUP":
            interaction_id = self._get_active_interaction_id(context)
            result = suggest_follow_up_tool(
                db=self.db,
                interaction_id=interaction_id,
                context=message
            )
            plan = result.get("follow_up_plan", {})
            reply = result.get("message", "Follow-up plan created.")
            return {
                "reply": reply,
                "interaction_data": plan,
                "action_taken": "suggest_follow_up",
                "suggestions": [
                    "Want me to log this follow-up as a scheduled task?",
                    "Shall I draft an email for this follow-up?"
                ]
            }

        elif intent == "SUMMARIZE":
            interaction_id = self._get_active_interaction_id(context)
            result = summarize_interaction_tool(
                db=self.db,
                text=message,
                interaction_id=interaction_id,
                style="detailed"
            )
            summary = result.get("summary", {})
            reply = result.get("message", "Summary created.")
            return {
                "reply": reply,
                "interaction_data": summary,
                "action_taken": "summarize_interaction",
                "suggestions": ["Would you like to save this summary?"]
            }

        elif intent == "GREETING":
            reply = "👋 Hello! I'm your HCP CRM assistant. You can tell me about an interaction (e.g., 'Met Dr. Smith today, discussed Product X efficacy, positive sentiment'), or ask me to analyze, summarize, or suggest follow-ups."
            return {
                "reply": reply,
                "interaction_data": {},
                "action_taken": "greeting",
                "suggestions": [
                    "Log a new interaction",
                    "Analyze sentiment of notes",
                    "Get follow-up recommendations"
                ]
            }

        else:
            # General query - use LLM for conversational response
            system = """You are an expert HCP CRM assistant for pharmaceutical field representatives.
Answer questions about HCP engagement, sales strategy, and help with logging interactions."""
            try:
                response = self.llm.invoke([
                    SystemMessage(content=system),
                    HumanMessage(content=message)
                ])
                reply = response.content
            except Exception:
                reply = "I'm here to help you log and manage HCP interactions. How can I assist you today?"

            return {
                "reply": reply,
                "interaction_data": {},
                "action_taken": "query",
                "suggestions": [
                    "Log a new HCP interaction",
                    "Analyze interaction sentiment",
                    "Get follow-up suggestions"
                ]
            }
