import logging
from typing import Dict, Any
from langgraph.graph import StateGraph, END
from app.agent.state import AgentState
from app.agent.llm import get_llm, INTENT_PROMPT, parse_json_from_text
from app.agent.tools import (
    node_log_interaction,
    node_edit_interaction,
    node_view_hcp_history,
    node_generate_followup_recommendations,
    node_hcp_profile_summary,
    node_database_update
)

logger = logging.getLogger(__name__)

# --- Graph Node Helper Functions ---

def node_receive_message(state: AgentState) -> Dict[str, Any]:
    """Receives user query and logs status."""
    return {
        "processing_status": "Understanding request..."
    }

def node_intent_detection(state: AgentState) -> Dict[str, Any]:
    """Classifies user intent."""
    llm = get_llm()
    message = state["chat_history"][-1]["content"]
    
    prompt = INTENT_PROMPT.format(message=message)
    response_text = llm.invoke(prompt)
    
    try:
        parsed = parse_json_from_text(response_text)
        intent = parsed.get("intent", "LOG_INTERACTION")
    except Exception as e:
        logger.error(f"Intent detection parsing failed: {e}. Defaulting to LOG_INTERACTION.")
        intent = "LOG_INTERACTION"
        
    return {
        "processing_status": "Detecting intent...",
        "last_executed_tool": intent
    }

def node_generate_response(state: AgentState) -> Dict[str, Any]:
    """Prepares conversational assistant response based on last execution result."""
    # Route immediately to fallback response if error is present
    if state.get("error_state"):
        chat_msg = {"role": "assistant", "content": f"[Error]: {state['error_state']}"}
        return {
            "chat_history": state["chat_history"] + [chat_msg],
            "processing_status": "Completed"
        }
        
    last_tool = state.get("last_executed_tool")
    if last_tool:
        last_tool = last_tool.upper()
    form = state.get("current_form_state") or {}
    hcp = state.get("active_hcp") or {}
    extraction = state.get("structured_extraction") or {}
    
    content = ""
    
    if last_tool in ["LOG_INTERACTION", "LOG"]:
        content = (
            f"Successfully logged interaction with **{hcp.get('name', 'HCP')}**.\n"
            f"- **Type:** {form.get('interaction_type', 'Meeting')}\n"
            f"- **Date:** {form.get('date')}\n"
            f"- **Time:** {form.get('time') or 'Not specified'}\n"
            f"- **Attendees:** {', '.join(form.get('attendees') or []) or 'None'}\n"
            f"- **Observed Sentiment:** {form.get('sentiment') or 'Neutral'}"
        )
    elif last_tool in ["EDIT_INTERACTION", "EDIT"]:
        content = (
            f"Updated interaction form details for **{hcp.get('name', 'HCP')}**:\n"
            f"- **Observed Sentiment:** {form.get('sentiment')}\n"
            f"- **Date:** {form.get('date')}"
        )
    elif last_tool in ["VIEW_HISTORY", "VIEW_HCP_HISTORY"]:
        history = extraction.get("hcp_history") or []
        if history:
            logs = "\n".join([f"- **{h['date']}** ({h['type']}): Discussed '{h['topics']}' (Sentiment: {h['sentiment']})" for h in history])
            content = f"Here are the previous interactions recorded for **{hcp.get('name')}**:\n{logs}"
        else:
            content = f"No previous interactions found in database for **{hcp.get('name')}**."
    elif last_tool in ["GENERATE_FOLLOWUP", "GENERATE_FOLLOWUPS", "FOLLOWUP"]:
        followups = extraction.get("ai_suggested_followups") or []
        if followups:
            logs = "\n".join([f"- {f}" for f in followups])
            content = f"AI Recommendations for next steps with **{hcp.get('name')}**:\n{logs}"
        else:
            content = "No follow-up recommendations could be generated."
    elif last_tool in ["HCP_PROFILE_SUMMARY", "PROFILE_SUMMARY"]:
        summary = extraction.get("profile_summary") or "Profile summary not available."
        content = f"Relationship profile summary for **{hcp.get('name')}**:\n{summary}"
    else:
        content = "Ready. Tell me what interaction details you'd like to log."
        
    chat_msg = {"role": "assistant", "content": content}
    return {
        "chat_history": state["chat_history"] + [chat_msg],
        "processing_status": "Completed"
    }

# --- Routing Guard Logic ---

def route_to_tool(state: AgentState) -> str:
    """Evaluates routing targets based on intent state key."""
    if state.get("error_state"):
        return "generate_response"
        
    intent = state.get("last_executed_tool")
    if intent == "LOG_INTERACTION":
        return "log_interaction"
    elif intent == "EDIT_INTERACTION":
        return "edit_interaction"
    elif intent == "VIEW_HISTORY":
        return "view_hcp_history"
    elif intent == "GENERATE_FOLLOWUP":
        return "generate_followup"
    elif intent == "PROFILE_SUMMARY":
        return "hcp_profile_summary"
    else:
        return "log_interaction"

# --- Compiled Graph Assembly ---

workflow = StateGraph(AgentState)

# Declare nodes
workflow.add_node("receive_message", node_receive_message)
workflow.add_node("intent_detection", node_intent_detection)
workflow.add_node("log_interaction", node_log_interaction)
workflow.add_node("edit_interaction", node_edit_interaction)
workflow.add_node("view_hcp_history", node_view_hcp_history)
workflow.add_node("generate_followup", node_generate_followup_recommendations)
workflow.add_node("hcp_profile_summary", node_hcp_profile_summary)
workflow.add_node("database_update", node_database_update)
workflow.add_node("generate_response", node_generate_response)

# Set workflow pathing
workflow.set_entry_point("receive_message")
workflow.add_edge("receive_message", "intent_detection")

# Routing paths
workflow.add_conditional_edges(
    "intent_detection",
    route_to_tool,
    {
        "log_interaction": "log_interaction",
        "edit_interaction": "edit_interaction",
        "view_hcp_history": "view_hcp_history",
        "generate_followup": "generate_followup",
        "hcp_profile_summary": "hcp_profile_summary",
        "generate_response": "generate_response"
    }
)

# Connect execution nodes to DB updates
workflow.add_edge("log_interaction", "database_update")
workflow.add_edge("edit_interaction", "database_update")
workflow.add_edge("view_hcp_history", "database_update")
workflow.add_edge("generate_followup", "database_update")
workflow.add_edge("hcp_profile_summary", "database_update")

# Persist -> Response -> END
workflow.add_edge("database_update", "generate_response")
workflow.add_edge("generate_response", END)

app_graph = workflow.compile()
