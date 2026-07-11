import logging
import json
from datetime import datetime, date
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from app.models.database import HCP, Interaction, FollowUp
from app.agent.state import AgentState
from app.schemas.pydantic_models import InteractionExtractSchema
from app.agent.llm import (
    get_llm, 
    parse_json_from_text, 
    EXTRACTION_PROMPT, 
    EDIT_PROMPT, 
    FOLLOWUP_PROMPT, 
    PROFILE_PROMPT
)

logger = logging.getLogger(__name__)

def resolve_hcp(db: Session, hcp_name: str) -> Optional[HCP]:
    """Helper to query/match an HCP by name (fuzzy query)."""
    if not hcp_name:
        return None
    
    clean_name = hcp_name.replace("Dr.", "").replace("Dr ", "").strip().lower()
    
    # Try exact match first
    hcp = db.query(HCP).filter(HCP.name.ilike(f"%{clean_name}%")).first()
    if hcp:
        return hcp
    
    # Try general wildcard search
    hcp = db.query(HCP).filter(HCP.name.ilike(f"%{hcp_name}%")).first()
    return hcp

# --- 1. Log Interaction Tool Node ---

def node_log_interaction(state: AgentState, config: Dict[str, Any]) -> Dict[str, Any]:
    """Extracts entity values from prompt and fills form state."""
    db: Session = config.get("configurable", {}).get("db")
    llm = get_llm()
    
    message = state["chat_history"][-1]["content"]
    current_date = datetime.now().strftime("%Y-%m-%d")
    
    prompt = EXTRACTION_PROMPT.format(message=message, current_date=current_date)
    response_text = llm.invoke(prompt)
    
    try:
        extracted = parse_json_from_text(response_text)
        # Validate using Pydantic
        validated = InteractionExtractSchema(**extracted).model_dump()
    except Exception as e:
        logger.error(f"Structured JSON Extraction failed: {e}")
        return {
            "error_state": "Structured JSON Validation Error. Could not parse details.",
            "processing_status": "Error",
            "last_executed_tool": "log_interaction"
        }
        
    # Match HCP directory profile
    hcp_name = validated.get("hcp_name") or ""
    hcp = resolve_hcp(db, hcp_name)
    
    active_hcp_dict = None
    if hcp:
        active_hcp_dict = {
            "id": hcp.id,
            "name": hcp.name,
            "specialty": hcp.specialty,
            "hospital": hcp.hospital,
            "email": hcp.email,
            "phone": hcp.phone
        }
        # Backfill name to match canonical directory spelling
        validated["hcp_name"] = hcp.name
    else:
        # Unknown HCP, keep the name but flag in active_hcp
        active_hcp_dict = {
            "id": None,
            "name": hcp_name,
            "specialty": "Unknown",
            "hospital": "Unknown",
            "email": None,
            "phone": None
        }

    # Format Date/Time to strings for Redux
    form_state = validated.copy()
    if isinstance(form_state.get("date"), (date, datetime)):
        form_state["date"] = form_state["date"].strftime("%Y-%m-%d")
    if isinstance(form_state.get("time"), (datetime, date)):
        form_state["time"] = form_state["time"].strftime("%H:%M")
        
    return {
        "current_form_state": form_state,
        "active_hcp": active_hcp_dict,
        "structured_extraction": validated,
        "last_executed_tool": "log_interaction",
        "processing_status": "Updating interaction...",
        "error_state": None
    }

# --- 2. Edit Interaction Tool Node ---

def node_edit_interaction(state: AgentState, config: Dict[str, Any]) -> Dict[str, Any]:
    """Corrects/modifies active form values without losing unchanged fields."""
    db: Session = config.get("configurable", {}).get("db")
    llm = get_llm()
    
    message = state["chat_history"][-1]["content"]
    current_form = json.dumps(state["current_form_state"])
    
    prompt = EDIT_PROMPT.format(current_form=current_form, message=message)
    response_text = llm.invoke(prompt)
    
    try:
        updated = parse_json_from_text(response_text)
        # Validate schema shape
        validated = InteractionExtractSchema(**updated).model_dump()
    except Exception as e:
        logger.error(f"Edit JSON parsing/validation failed: {e}")
        return {
            "error_state": "Edit parsing validation failed.",
            "processing_status": "Error",
            "last_executed_tool": "edit_interaction"
        }
        
    # Check if HCP name was updated
    hcp_name = validated.get("hcp_name") or ""
    hcp = resolve_hcp(db, hcp_name)
    active_hcp_dict = state["active_hcp"]
    
    if hcp and (not active_hcp_dict or active_hcp_dict.get("id") != hcp.id):
        active_hcp_dict = {
            "id": hcp.id,
            "name": hcp.name,
            "specialty": hcp.specialty,
            "hospital": hcp.hospital,
            "email": hcp.email,
            "phone": hcp.phone
        }
        validated["hcp_name"] = hcp.name
    
    # Format dates
    form_state = validated.copy()
    if isinstance(form_state.get("date"), (date, datetime)):
        form_state["date"] = form_state["date"].strftime("%Y-%m-%d")
        
    return {
        "current_form_state": form_state,
        "active_hcp": active_hcp_dict,
        "structured_extraction": validated,
        "last_executed_tool": "edit_interaction",
        "processing_status": "Updating interaction...",
        "error_state": None
    }

# --- 3. View HCP History Tool Node ---

def node_view_hcp_history(state: AgentState, config: Dict[str, Any]) -> Dict[str, Any]:
    """Retrieves previous interaction logs for matched HCP."""
    db: Session = config.get("configurable", {}).get("db")
    
    # Extract HCP name to match
    message = state["chat_history"][-1]["content"]
    
    # Determine which doctor name to lookup
    hcp_name = ""
    if state["active_hcp"] and state["active_hcp"].get("name"):
        hcp_name = state["active_hcp"]["name"]
    else:
        # Fallback: extract name from message
        words = message.split()
        for i, word in enumerate(words):
            if word.lower() in ["dr.", "dr", "doctor"] and i + 1 < len(words):
                hcp_name = words[i+1].strip(",.!?")
                
    hcp = resolve_hcp(db, hcp_name)
    
    if not hcp:
        return {
            "error_state": f"HCP '{hcp_name or 'unspecified'}' not found in directory. Unable to view history.",
            "processing_status": "Error",
            "last_executed_tool": "view_hcp_history"
        }
        
    # Query database interactions
    interactions = db.query(Interaction).filter(Interaction.hcp_id == hcp.id).order_by(Interaction.date.desc()).limit(3).all()
    
    history_logs = []
    for log in interactions:
        history_logs.append({
            "date": log.date.strftime("%Y-%m-%d") if log.date else "Unknown",
            "type": log.interaction_type or "Unknown",
            "topics": log.topics_discussed or "None",
            "sentiment": log.sentiment or "Neutral"
        })
        
    active_hcp_dict = {
        "id": hcp.id,
        "name": hcp.name,
        "specialty": hcp.specialty,
        "hospital": hcp.hospital,
        "email": hcp.email,
        "phone": hcp.phone
    }
        
    return {
        "active_hcp": active_hcp_dict,
        "structured_extraction": {
            "hcp_history": history_logs
        },
        "last_executed_tool": "view_hcp_history",
        "processing_status": "Retrieving history...",
        "error_state": None
    }

# --- 4. Generate Follow-up Recommendations Tool Node ---

def node_generate_followup_recommendations(state: AgentState, config: Dict[str, Any]) -> Dict[str, Any]:
    """Generates dynamic AI follow-up suggestions from the active interaction form."""
    llm = get_llm()
    
    topics = state["current_form_state"].get("topics_discussed") or "General pharma portfolio discussion"
    outcomes = state["current_form_state"].get("outcomes") or "No outcomes specified"
    current_followups = state["current_form_state"].get("followup_actions") or ""
    
    prompt = FOLLOWUP_PROMPT.format(topics=topics, outcomes=outcomes, followups=current_followups)
    response_text = llm.invoke(prompt)
    
    try:
        suggestions = parse_json_from_text(response_text)
        if not isinstance(suggestions, list):
            suggestions = [suggestions]
    except Exception as e:
        logger.error(f"Followup suggestions parse failed: {e}")
        suggestions = [
            "Schedule follow-up call in 2 weeks",
            "Email clinical efficacy trial PDF",
            "Follow-up on product samples inventory"
        ]
        
    # Store dynamic recommendations in structured_extraction
    return {
        "structured_extraction": {
            "ai_suggested_followups": suggestions
        },
        "last_executed_tool": "generate_followup",
        "processing_status": "Generating recommendations...",
        "error_state": None
    }

# --- 5. HCP Profile Summary Tool Node ---

def node_hcp_profile_summary(state: AgentState, config: Dict[str, Any]) -> Dict[str, Any]:
    """Creates a relationships overview card for matching HCP."""
    db: Session = config.get("configurable", {}).get("db")
    llm = get_llm()
    
    # Resolve doctor
    hcp_name = ""
    if state["active_hcp"] and state["active_hcp"].get("name"):
        hcp_name = state["active_hcp"]["name"]
    else:
        message = state["chat_history"][-1]["content"]
        words = message.split()
        for i, word in enumerate(words):
            if word.lower() in ["dr.", "dr", "doctor"] and i + 1 < len(words):
                hcp_name = words[i+1].strip(",.!?")
                
    hcp = resolve_hcp(db, hcp_name)
    if not hcp:
        return {
            "error_state": f"HCP '{hcp_name or 'unspecified'}' not found in directory. Cannot summarize profile.",
            "processing_status": "Error",
            "last_executed_tool": "hcp_profile_summary"
        }
        
    # Count past database interactions
    count = db.query(Interaction).filter(Interaction.hcp_id == hcp.id).count()
    
    prompt = PROFILE_PROMPT.format(
        name=hcp.name,
        specialty=hcp.specialty,
        hospital=hcp.hospital,
        email=hcp.email or "None",
        phone=hcp.phone or "None",
        count=count
    )
    
    response = llm.invoke(prompt)
    summary_text = response.content if hasattr(response, "content") else response
    
    active_hcp_dict = {
        "id": hcp.id,
        "name": hcp.name,
        "specialty": hcp.specialty,
        "hospital": hcp.hospital,
        "email": hcp.email,
        "phone": hcp.phone
    }
    
    return {
        "active_hcp": active_hcp_dict,
        "structured_extraction": {
            "profile_summary": summary_text
        },
        "last_executed_tool": "hcp_profile_summary",
        "processing_status": "Analyzing profile...",
        "error_state": None
    }

# --- 6. Database Update Node ---

def node_database_update(state: AgentState, config: Dict[str, Any]) -> Dict[str, Any]:
    """Persists the form values to the interactions and followups tables."""
    db: Session = config.get("configurable", {}).get("db")
    
    last_tool = state.get("last_executed_tool")
    # Only save to DB if we logged or edited an interaction
    if last_tool not in ["log_interaction", "edit_interaction"]:
        return {
            "processing_status": "Saving to database..."
        }
        
    active_hcp = state.get("active_hcp")
    if not active_hcp or not active_hcp.get("id"):
        return {
            "error_state": "Unable to save interaction. No matched HCP in the database.",
            "processing_status": "Error"
        }
        
    form = state.get("current_form_state") or {}
    
    # Parse Date and Time strings back to objects for SQLAlchemy
    int_date = None
    if form.get("date"):
        try:
            int_date = datetime.strptime(form["date"], "%Y-%m-%d").date()
        except:
            int_date = date.today()
            
    int_time = None
    if form.get("time"):
        try:
            int_time = datetime.strptime(form["time"], "%H:%M").time()
        except:
            pass
            
    # Persist interaction record
    try:
        interaction_log = Interaction(
            hcp_id=active_hcp["id"],
            interaction_type=form.get("interaction_type") or "Meeting",
            date=int_date,
            time=int_time,
            attendees=form.get("attendees") or [],
            topics_discussed=form.get("topics_discussed") or "",
            materials_shared=form.get("materials_shared") or [],
            samples_distributed=form.get("samples_distributed") or [],
            sentiment=form.get("sentiment") or "Neutral",
            outcomes=form.get("outcomes") or "",
            followup_actions=form.get("followup_actions") or "",
            summary=form.get("topics_discussed") or "Interaction logged."
        )
        db.add(interaction_log)
        db.flush() # Flush to populate ID
        
        # If there are follow-up actions, save them as followups
        if form.get("followup_actions"):
            followup_task = FollowUp(
                interaction_id=interaction_log.id,
                hcp_id=active_hcp["id"],
                description=form["followup_actions"],
                status="Pending",
                due_date=int_date # Set default due date to same as interaction
            )
            db.add(followup_task)
            
        db.commit()
        
        return {
            "current_interaction": {
                "id": interaction_log.id,
                "hcp_id": interaction_log.hcp_id,
                "sentiment": interaction_log.sentiment,
                "date": str(interaction_log.date)
            },
            "processing_status": "Saving to database...",
            "error_state": None
        }
    except Exception as e:
        db.rollback()
        logger.error(f"Database write failure: {e}")
        return {
            "error_state": f"Database write failure: {str(e)}",
            "processing_status": "Error"
        }
