import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from app.api.deps import get_db
from app.agent.graph import app_graph
from app.agent.state import AgentState

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api")

# --- Request Models ---

class ChatRequest(BaseModel):
    message: str
    chat_history: List[Dict[str, str]] = []
    current_form_state: Dict[str, Any] = {}
    active_hcp: Optional[Dict[str, Any]] = None

class LogRequest(BaseModel):
    message: str

class EditRequest(BaseModel):
    message: str
    current_form_state: Dict[str, Any]

class RecommendRequest(BaseModel):
    current_form_state: Dict[str, Any]

# --- Helper to Execute Graph ---

def run_agent_workflow(initial_state: Dict[str, Any], db: Session) -> Dict[str, Any]:
    """Helper to run the LangGraph workflow with database session config."""
    config = {"configurable": {"db": db}}
    try:
        # LangGraph StateGraph invoke
        result = app_graph.invoke(initial_state, config=config)
        return result
    except Exception as e:
        logger.error(f"LangGraph execution failed: {e}")
        raise HTTPException(status_code=500, detail=f"AI Agent execution error: {str(e)}")

# --- Endpoints ---

@router.post("/chat")
def chat_endpoint(req: ChatRequest, db: Session = Depends(get_db)):
    """Main conversational endpoint used by the AI assistant chat panel."""
    state: AgentState = {
        "chat_history": req.chat_history + [{"role": "user", "content": req.message}],
        "current_form_state": req.current_form_state,
        "active_hcp": req.active_hcp,
        "current_interaction": None,
        "last_executed_tool": None,
        "processing_status": "Starting",
        "structured_extraction": None,
        "error_state": None
    }
    return run_agent_workflow(state, db)

@router.post("/interactions/log")
def log_interaction_endpoint(req: LogRequest, db: Session = Depends(get_db)):
    """Directly log an interaction via extraction prompt routing."""
    state: AgentState = {
        "chat_history": [{"role": "user", "content": req.message}],
        "current_form_state": {},
        "active_hcp": None,
        "current_interaction": None,
        "last_executed_tool": "LOG_INTERACTION",  # Pre-steer intent node
        "processing_status": "Starting",
        "structured_extraction": None,
        "error_state": None
    }
    return run_agent_workflow(state, db)

@router.post("/interactions/edit")
def edit_interaction_endpoint(req: EditRequest, db: Session = Depends(get_db)):
    """Directly edit details of the current active form."""
    state: AgentState = {
        "chat_history": [{"role": "user", "content": req.message}],
        "current_form_state": req.current_form_state,
        "active_hcp": {"name": req.current_form_state.get("hcp_name")} if req.current_form_state and req.current_form_state.get("hcp_name") else None,
        "current_interaction": None,
        "last_executed_tool": "EDIT_INTERACTION",
        "processing_status": "Starting",
        "structured_extraction": None,
        "error_state": None
    }
    return run_agent_workflow(state, db)

@router.get("/hcp/history/{hcp_name}")
def get_hcp_history_endpoint(hcp_name: str, db: Session = Depends(get_db)):
    """Query past interactions for an HCP using LangGraph history node routing."""
    state: AgentState = {
        "chat_history": [{"role": "user", "content": f"Show history for Dr. {hcp_name}"}],
        "current_form_state": {},
        "active_hcp": {"name": hcp_name},
        "current_interaction": None,
        "last_executed_tool": "VIEW_HISTORY",
        "processing_status": "Starting",
        "structured_extraction": None,
        "error_state": None
    }
    return run_agent_workflow(state, db)

@router.get("/hcp/profile/{hcp_name}")
def get_hcp_profile_endpoint(hcp_name: str, db: Session = Depends(get_db)):
    """Retrieve HCP profile summary using LangGraph profile node routing."""
    state: AgentState = {
        "chat_history": [{"role": "user", "content": f"Show profile summary for Dr. {hcp_name}"}],
        "current_form_state": {},
        "active_hcp": {"name": hcp_name},
        "current_interaction": None,
        "last_executed_tool": "PROFILE_SUMMARY",
        "processing_status": "Starting",
        "structured_extraction": None,
        "error_state": None
    }
    return run_agent_workflow(state, db)

@router.post("/followups/recommend")
def recommend_followups_endpoint(req: RecommendRequest, db: Session = Depends(get_db)):
    """Generate follow-up recommendations for the active form using LangGraph recommendations node routing."""
    state: AgentState = {
        "chat_history": [{"role": "user", "content": "Suggest follow-up tasks"}],
        "current_form_state": req.current_form_state,
        "active_hcp": None,
        "current_interaction": None,
        "last_executed_tool": "GENERATE_FOLLOWUP",
        "processing_status": "Starting",
        "structured_extraction": None,
        "error_state": None
    }
    return run_agent_workflow(state, db)
