from typing import TypedDict, List, Dict, Optional, Any

class AgentState(TypedDict):
    chat_history: List[Dict[str, str]]       # History of user and assistant messages
    current_form_state: Dict[str, Any]       # The current Left Panel form fields
    active_hcp: Optional[Dict[str, Any]]     # Matched HCP directory info (id, name, specialty, hospital)
    current_interaction: Optional[Dict[str, Any]] # The saved database interaction instance (if any)
    last_executed_tool: Optional[str]        # Name of the tool triggered in the current turn
    processing_status: str                   # Sequenced UX execution status string
    structured_extraction: Optional[Dict[str, Any]] # Validated extracted entity fields
    error_state: Optional[str]               # Error description for debugging or graceful exit
