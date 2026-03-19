# 🏥 HCP CRM — AI-First Life Sciences Field Intelligence

An AI-first Customer Relationship Management (CRM) system designed for pharmaceutical **field representatives** to log, manage, and analyze interactions with Healthcare Professionals (HCPs).

---

## 📐 Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                     React Frontend                       │
│  ┌─────────────────┐    ┌──────────────────────────┐    │
│  │ Structured Form │    │   AI Chat Panel          │    │
│  │ (InteractionForm│    │   (LangGraph Agent via   │    │
│  │  + Redux)       │    │    FastAPI WebSocket)    │    │
│  └────────┬────────┘    └───────────┬──────────────┘    │
│           │ REST                    │ REST               │
└───────────┼─────────────────────────┼───────────────────┘
            ▼                         ▼
┌─────────────────────────────────────────────────────────┐
│                   FastAPI Backend                        │
│  ┌──────────────┐  ┌─────────────┐  ┌───────────────┐  │
│  │ /interactions│  │   /chat     │  │   /hcps       │  │
│  │  CRUD API    │  │  (LangGraph │  │   Seed/List   │  │
│  │              │  │   Agent)    │  │               │  │
│  └──────────────┘  └──────┬──────┘  └───────────────┘  │
└─────────────────────────────────────────────────────────┘
                             │
            ┌────────────────▼──────────────────┐
            │          LangGraph Agent           │
            │  ┌─────────────────────────────┐  │
            │  │    Intent Classification    │  │
            │  │    (llama-3.3-70b-versatile)│  │
            │  └──────────────┬──────────────┘  │
            │                 │                  │
            │    ┌────────────▼────────────┐     │
            │    │      Tool Router        │     │
            │    └──┬──┬──┬──┬──┬─────────┘     │
            │       │  │  │  │  │               │
            │   [T1][T2][T3][T4][T5]            │
            └────────────────────────────────────┘
                             │
            ┌────────────────▼──────────────────┐
            │    Groq LLM (gemma2-9b-it)        │
            │    + PostgreSQL/SQLite Database    │
            └───────────────────────────────────┘
```

---

## 🤖 LangGraph AI Agent & 5 Tools

The `HCPAgent` class in `backend/app/agents/hcp_agent.py` orchestrates a LangGraph-based pipeline that:

1. **Classifies user intent** using `llama-3.3-70b-versatile`
2. **Routes to the appropriate tool** based on classification
3. **Executes the tool** using `gemma2-9b-it` (primary) or `llama-3.3-70b-versatile` (reasoning tasks)
4. **Returns structured results** with human-readable messages and data

### Tool 1: `log_interaction_tool` 📋
**Purpose**: Parse free-text interaction notes and persist to DB.

**Flow**:
- Takes raw text + optional form fields
- Calls `gemma2-9b-it` with entity extraction prompt
- Extracts: HCP name, interaction type, date, topics, sentiment, materials, follow-up
- Merges AI-extracted fields with explicit form fields (explicit = higher priority)
- Persists `Interaction` record to PostgreSQL
- Returns structured interaction data and ID

**Example input**: `"Met Dr. Chen today, discussed Product X efficacy, she was enthusiastic, shared clinical brochure"`

### Tool 2: `edit_interaction_tool` ✏️
**Purpose**: Modify a previously logged interaction.

**Flow**:
- Accepts an `interaction_id` + dict of explicit `updates`
- Optionally accepts a natural language `edit_note`
- If edit_note provided: LLM extracts the fields to change
- Merges AI-extracted updates with explicit updates
- Applies changes to DB record using SQLAlchemy `setattr`
- Returns list of updated fields

**Example input**: `"Actually the sentiment was neutral, not positive"` → updates `sentiment` field

### Tool 3: `analyze_sentiment_tool` 🎯
**Purpose**: Deep sentiment analysis with sales intelligence.

**Flow**:
- Sends notes to `llama-3.3-70b-versatile` for nuanced analysis
- Returns: sentiment label, score (0.0–1.0), emotional indicators, prescribing intent, objections, positive signals
- Optionally updates the DB record's sentiment fields
- Guides rep's next engagement strategy

### Tool 4: `suggest_follow_up_tool` 📅
**Purpose**: Generate personalized next-best-action recommendations.

**Flow**:
- Loads interaction context from DB
- Sends to `llama-3.3-70b-versatile` for strategic planning
- Returns: recommended action, timing, suggested date, channel, talking points, materials to share, priority
- Optionally persists follow-up data back to interaction record

### Tool 5: `summarize_interaction_tool` 📝
**Purpose**: Convert verbose notes into CRM-ready structured summaries.

**Flow**:
- Accepts raw text + optional `interaction_id` + style (concise/detailed)
- Returns: short summary, detailed summary, key outcomes, action items, products mentioned, meeting outcome
- Saves `ai_summary` back to the interaction record

---

## 🧠 Intent Classification Flow

```
User Message
     │
     ▼
classify_intent() [llama-3.3-70b-versatile]
     │
     ├── LOG      → log_interaction_tool    → auto-fills React form
     ├── EDIT     → edit_interaction_tool   → updates DB record
     ├── SENTIMENT→ analyze_sentiment_tool  → returns analysis card
     ├── FOLLOWUP → suggest_follow_up_tool  → returns action plan
     ├── SUMMARIZE→ summarize_interaction_tool → returns summary
     ├── GREETING → friendly welcome message
     └── QUERY    → conversational LLM response
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 18, Redux Toolkit, Axios |
| **State Management** | Redux (interactionSlice, chatSlice, uiSlice) |
| **UI** | Custom CSS with Google Inter font |
| **Backend** | Python 3.11, FastAPI |
| **AI Agent** | LangGraph |
| **Primary LLM** | Groq `gemma2-9b-it` |
| **Reasoning LLM** | Groq `llama-3.3-70b-versatile` |
| **Database** | PostgreSQL (prod) / SQLite (dev) |
| **ORM** | SQLAlchemy |

---

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.11+
- Groq API Key ([get free at console.groq.com](https://console.groq.com))

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your GROQ_API_KEY

# Run the server
uvicorn app.main:app --reload --port 8000
```

Backend runs at: `http://localhost:8000`
API Docs: `http://localhost:8000/docs`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env
# Default: REACT_APP_API_URL=http://localhost:8000/api

# Start development server
npm start
```

Frontend runs at: `http://localhost:3000`

### Docker (Full Stack)

```bash
# Set your API key
export GROQ_API_KEY=your_key_here

# Run all services
docker-compose up --build
```

---

## 📁 Project Structure

```
hcp-crm/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── agents/
│   │   │   └── hcp_agent.py     # LangGraph agent + 5 tools
│   │   ├── api/
│   │   │   ├── interactions.py  # CRUD endpoints
│   │   │   ├── chat.py          # AI chat endpoint
│   │   │   └── hcps.py          # HCP management
│   │   ├── models/
│   │   │   └── interaction_model.py  # SQLAlchemy models
│   │   ├── schemas/
│   │   │   └── schemas.py       # Pydantic schemas
│   │   └── database/
│   │       └── db.py            # DB connection
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.js               # Root component
│   │   ├── pages/
│   │   │   └── LogInteractionScreen.js  # Main screen
│   │   ├── components/
│   │   │   ├── InteractionForm.js  # Structured form
│   │   │   ├── ChatPanel.js        # AI chat interface
│   │   │   ├── InteractionHistory.js
│   │   │   ├── TopNav.js
│   │   │   └── Notification.js
│   │   ├── store/
│   │   │   ├── index.js          # Redux store
│   │   │   ├── interactionSlice.js
│   │   │   ├── chatSlice.js
│   │   │   └── uiSlice.js
│   │   └── services/
│   │       └── api.js            # Axios instance
│   ├── package.json
│   └── Dockerfile
└── docker-compose.yml
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/interactions/` | List all interactions |
| `POST` | `/api/interactions/` | Create interaction (direct) |
| `PUT` | `/api/interactions/{id}` | Update interaction |
| `DELETE` | `/api/interactions/{id}` | Delete interaction |
| `POST` | `/api/chat/` | Send message to AI agent |
| `GET` | `/api/hcps/` | List HCPs |
| `GET` | `/api/hcps/seed` | Seed demo HCPs |

### Chat Payload Example

```json
{
  "message": "Met Dr. Chen today, discussed Product X efficacy, positive sentiment, shared brochure",
  "context": {
    "interaction_id": 5,
    "form_data": { "hcp_name": "Dr. Chen" }
  }
}
```

---

## 🔑 Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GROQ_API_KEY` | Groq API token ([get here](https://console.groq.com)) | ✅ Yes |
| `DATABASE_URL` | PostgreSQL connection string | No (SQLite fallback) |
| `REACT_APP_API_URL` | Backend API base URL | No (default: localhost:8000/api) |

---

## 💡 Key Design Decisions

1. **Dual-mode logging**: Users can use the structured form OR the chat — both sync via Redux state
2. **AI auto-fill**: When the agent logs an interaction, it automatically populates the form fields via Redux
3. **Groq for speed**: Groq's inference is ~10x faster than standard OpenAI, critical for real-time CRM use
4. **SQLite fallback**: Works without a PostgreSQL setup for easy local development
5. **Sentiment-aware UX**: Color-coded sentiment badges and scores throughout the UI

---

## 📄 License

MIT License — Feel free to use and extend.
