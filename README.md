# AI-First CRM HCP Module

An AI-First Customer Relationship Management (CRM) module focused exclusively on the **Log HCP Interaction Screen**. The system features a split-screen dashboard consisting of an **AI-Controlled Log HCP Interaction Form** on the left panel, and an **AI Assistant Chat** on the right panel.

The left form is completely read-only and is driven exclusively by the AI assistant using **LangGraph** and the **Groq API (`llama-3.3-70b-versatile`)**. All additions, corrections, and modifications are parsed from natural language in the chat and synchronized with the frontend's Redux Toolkit store.

---

## 1. Project Overview
This project solves a common pain point in modern healthcare relationship management: the overhead of manually entering clinical interaction logs. By providing an AI-controlled split-screen interface, users describe interactions in natural language, and the AI agent automatically extracts entities, updates the database, and syncs the form inputs in real-time. The user never modifies form fields manually.

## 2. Features
* **AI-Controlled Split Screen:** Read-only form on the left, interactive chat panel on the right.
* **Natural Language Entity Extraction:** Automated parsing of HCP names, dates, times, attendees, topics, materials shared, and samples distributed.
* **Selective Form Correction:** AI resolves targeted updates (e.g., *"Actually, the sentiment was negative"*) while preserving all other form fields.
* **Directory Matching:** Automatic lookups in the HCP directory to bind interactions to validated doctor records.
* **Clinical Profiling:** Instant generation of HCP interaction summaries and relationship cards.
* **Suggested Next Steps:** Automated follow-up task recommendations based on discussion topics.
* **Real-time Status Tracking:** UI indicators cycling through the active LangGraph nodes.

---

## 3. Architecture & Tech Stack

### Tech Stack
* **Frontend:** React 18, TypeScript, Redux Toolkit, Vite, Vanilla CSS (Inter Font).
* **Backend:** FastAPI, LangGraph, LangChain, Groq LLM API.
* **Database:** PostgreSQL (via psycopg2 & SQLAlchemy ORM), Alembic migrations.

### Data Flow Diagram
```
┌────────────────────────────────────────────────────────┐
│                      React Client                      │
│                Redux Toolkit Form State                │
└───────────▲────────────────────────────────┬───────────┘
            │                                │
            │ JSON Updates                   │ POST /api/chat
            │                                │
┌───────────┴────────────────────────────────▼───────────┐
│                     FastAPI Server                     │
│                 LangGraph State Manager                │
┌───────────▲────────────────────────────────┬───────────┘
            │                                │
            │ Query / Write                  │ Invoke LLM
            │                                │
┌───────────┴──────────┐          ┌──────────▼───────────┐
│      PostgreSQL      │          │     Groq LLM API     │
│    SQLAlchemy ORM    │          │(llama-3.3-70b-versatile)│
└──────────────────────┘          └──────────────────────┘
```

---

## 4. Project Folder Structure

```text
├── backend/
│   ├── alembic/          # Database migrations configuration
│   ├── app/
│   │   ├── api/          # FastAPI routers (endpoints.py)
│   │   ├── agent/        # LangGraph workflow and tools (graph.py, tools.py)
│   │   ├── core/         # Core settings and DB connection (config.py, db.py)
│   │   ├── models/       # SQLAlchemy tables definitions (database.py)
│   │   ├── schemas/      # Pydantic validation schemas (pydantic_models.py)
│   │   ├── seed.py       # DB seeder for Dr. Smith, Dr. John, Dr. Jane
│   │   ├── main.py       # FastAPI application entrypoint
│   │   ├── test_agent.py # Standalone LangGraph verification test
│   │   └── test_endpoints.py # Live HTTP endpoint integration test
│   ├── alembic.ini       # Alembic ini file
│   ├── requirements.txt  # Python package requirements
│   └── .env.example      # Environment variables template
├── frontend/
│   ├── src/
│   │   ├── components/   # React components (Header, FormPanel, ChatPanel)
│   │   ├── store/        # Redux store configuration and slices
│   │   ├── styles/       # CSS layout and components styles
│   │   ├── App.tsx       # Layout container and Toast alerts
│   │   └── main.tsx      # React bootstrap
│   ├── package.json      # Node scripts and dependencies
│   ├── tsconfig.json     # TypeScript configuration
│   └── vite.config.ts    # Vite proxy server configuration
├── README.md             # This document
└── .gitignore            # Git exclusion rules
```

---

## 5. LangGraph Workflow

The agent utilizes a StateGraph pipeline that manages the workflow:

1. **START:** A message is received containing the user's text and current form states.
2. **Intent Detection Node:** Inspects text to identify the appropriate path (Logging, Editing, History, Profile, or Recommendations).
3. **Extraction Node:** If logging/editing, prompts the LLM to extract field values.
4. **Validation Node:** Passes the extraction dict to a Pydantic schema for type-safety and field validation.
5. **Tool Execution Node:** Evaluates the resolved tool:
   - `log_interaction` -> Stores new interaction.
   - `edit_interaction` -> Merges corrections selectively.
   - `view_hcp_history` -> Lists past database records.
   - `generate_followup` -> Logs recommended next steps.
   - `hcp_profile_summary` -> Summarizes clinical interactions.
6. **DB Sync Node:** Commits all changes to PostgreSQL.
7. **Response Formatter Node:** Returns the assistant message log and updated form values.
8. **END:** State returned to frontend to update Redux.

---

## 6. API Endpoints

FastAPI exposes the following REST endpoints:

| Endpoint | Method | Description |
|---|---|---|
| `/api/chat` | `POST` | Processes chat inputs and returns updated state. |
| `/api/interactions/log` | `POST` | Directly parses and logs a interaction description. |
| `/api/interactions/edit` | `POST` | Updates active form values selectively. |
| `/api/hcp/history/{hcp_name}`| `GET` | Returns past interactions. |
| `/api/hcp/profile/{hcp_name}`| `GET` | Compiles relationships card metadata. |
| `/api/followups/recommend` | `POST` | Returns suggested tasks based on active form. |
| `/api/hcps` | `GET` | Returns seeded clinic doctors list. |

### Swagger Documentation
The interactive API documentation is available at `http://localhost:8000/docs` (or `/redoc`) when the backend server is running.

---

## 7. Setup & Execution

### Prerequisites
* Node.js (v18+)
* Python (v3.10+)
* PostgreSQL instance

### Environment Variables
Create a `.env` file in the `backend/` folder based on `.env.example`:
```env
# Database Connection URL (PostgreSQL)
DATABASE_URL=postgresql://username:password@localhost:5432/database_name

# Groq API Credentials
GROQ_API_KEY=your_groq_api_key_here

# Server host and port
HOST=0.0.0.0
PORT=8000
```

### PostgreSQL Setup & Database Migrations
1. Create a database in your PostgreSQL instance (e.g., named `products_db`).
2. Run Alembic migrations to construct the schema:
   ```bash
   cd backend
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux/macOS:
   source .venv/bin/activate

   pip install -r requirements.txt
   python -m alembic upgrade head
   ```
*Note: On startup, the server automatically seeds the database with three demo doctors (`Dr. Smith`, `Dr. John`, and `Dr. Jane`) if the table is empty.*

### Running the Application

#### Start the Backend:
```bash
cd backend
.venv\Scripts\activate
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

#### Start the Frontend:
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000` to access the application.

---

## 8. Standalone & Integration Testing

We provide scripts to test both the agent workflow and FastAPI routers:

### 1. Test Agent standalone workflow
```bash
cd backend
.venv\Scripts\activate
python -m app.test_agent
```
*Tests tool nodes, prompt routing, and entity updates directly on PostgreSQL.*

### 2. Test HTTP Endpoints
Ensure your backend server is running on `localhost:8000`, then execute:
```bash
cd backend
.venv\Scripts\activate
python -m app.test_endpoints
```
*Queries routes (/api/chat, /api/interactions/edit, etc.) and logs JSON outputs.*

---

## 9. Future Improvements
* **Voice Recording Integration:** Support voice dictation directly from the voice note consent box.
* **Streaming Logs:** Stream extraction and tool node status step-updates instead of client-side simulations.
* **Offline Synchronization:** Store interactions in IndexedDB and sync to PostgreSQL once connectivity is restored.

---

## 10. License
Distributed under the MIT License. See `LICENSE` for more details.
