import logging
from sqlalchemy.orm import Session
from app.core.db import SessionLocal, engine, Base
from app.agent.graph import app_graph
from app.seed import seed_db

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("test_agent")

def print_result(step_title: str, result: dict):
    print(f"\n==================================================")
    print(f" TEST CASE: {step_title.upper()}")
    print(f"==================================================")
    print(f"Status: {result.get('processing_status')}")
    print(f"Last Executed Tool: {result.get('last_executed_tool')}")
    print(f"Active HCP: {result.get('active_hcp')}")
    print(f"Current Form: {result.get('current_form_state')}")
    print(f"Error: {result.get('error_state')}")
    
    # Print the assistant's response
    if result.get("chat_history"):
        last_msg = result["chat_history"][-1]
        try:
            print(f"\nAssistant Response:\n{last_msg['content']}\n")
        except UnicodeEncodeError:
            print(f"\nAssistant Response:\n{last_msg['content'].encode('ascii', 'replace').decode('ascii')}\n")

def run_tests():
    # Setup test database
    Base.metadata.create_all(bind=engine)
    seed_db()
    
    db: Session = SessionLocal()
    
    # Initialize base state
    state = {
        "chat_history": [],
        "current_form_state": {},
        "active_hcp": None,
        "current_interaction": None,
        "last_executed_tool": None,
        "processing_status": "Starting",
        "structured_extraction": None,
        "error_state": None
    }
    
    config = {"configurable": {"db": db}}
    
    try:
        # Test Case 1: Log Interaction
        print("\nSending message to log interaction...")
        state["chat_history"].append({
            "role": "user", 
            "content": "Today I met Dr. Smith and we had a meeting. Discussed Product X safety. Sentiment was positive. I shared the oncology brochure and distributed 3 starter kits. Sarah also attended."
        })
        
        result_1 = app_graph.invoke(state, config=config)
        print_result("1. Log Interaction Tool", result_1)
        
        # Test Case 2: Edit Interaction (Pass output of Test 1 back into input state)
        state_2 = result_1.copy()
        state_2["chat_history"].append({
            "role": "user",
            "content": "Actually change the sentiment to negative."
        })
        
        result_2 = app_graph.invoke(state_2, config=config)
        print_result("2. Edit Interaction Tool", result_2)
        
        # Test Case 3: View History
        state_3 = result_2.copy()
        state_3["chat_history"].append({
            "role": "user",
            "content": "What did I discuss with Dr. Smith last month?"
        })
        
        result_3 = app_graph.invoke(state_3, config=config)
        print_result("3. View History Tool", result_3)
        
        # Test Case 4: Generate Follow-ups
        state_4 = result_2.copy()  # Start from the logged/edited state
        state_4["chat_history"].append({
            "role": "user",
            "content": "What follow-up should I schedule?"
        })
        
        result_4 = app_graph.invoke(state_4, config=config)
        print_result("4. Follow-up Recommendations Tool", result_4)
        
        # Test Case 5: Profile Summary
        state_5 = result_2.copy()
        state_5["chat_history"].append({
            "role": "user",
            "content": "Show me Dr. Smith's profile."
        })
        
        result_5 = app_graph.invoke(state_5, config=config)
        print_result("5. HCP Profile Summary Tool", result_5)
        
        print("\nAll independent LangGraph tool node tests completed successfully.")
        
    finally:
        db.close()

if __name__ == "__main__":
    run_tests()
