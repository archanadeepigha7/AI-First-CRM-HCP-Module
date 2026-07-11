import requests
import json
import sys

BASE_URL = "http://localhost:8000/api"

def print_response(title: str, response):
    print(f"\n==================================================")
    print(f" ENDPOINT: {title.upper()}")
    print(f"==================================================")
    print(f"Status Code: {response.status_code}")
    try:
        data = response.json()
        print("Response JSON:")
        # Render a clean portion of the response to keep logs readable
        if "chat_history" in data:
            print(f"- Assistant Reply: {data['chat_history'][-1]['content']}")
            print(f"- Form State: {data.get('current_form_state')}")
            print(f"- Matched HCP: {data.get('active_hcp')}")
            print(f"- Tool Status: {data.get('processing_status')}")
        else:
            print(json.dumps(data, indent=2))
    except Exception as e:
        print(f"Error parsing response: {e}")
        print(f"Raw Output: {response.text}")

def test_endpoints():
    session = requests.Session()
    
    # 1. Test POST /api/chat (Log interaction request)
    print("\n[1] Testing POST /api/chat (Logging interaction)...")
    chat_payload = {
        "message": "Met with Dr. Smith today. We discussed product X safety. Sentiment was positive. I distributed 3 starter kits.",
        "chat_history": [],
        "current_form_state": {},
        "active_hcp": None
    }
    r = session.post(f"{BASE_URL}/chat", json=chat_payload)
    print_response("POST /api/chat", r)
    if r.status_code != 200:
        return
        
    last_state = r.json()
    
    # 2. Test POST /api/interactions/edit (Change sentiment)
    print("\n[2] Testing POST /api/interactions/edit (Selectively editing sentiment)...")
    edit_payload = {
        "message": "Actually change the sentiment to negative.",
        "current_form_state": last_state.get("current_form_state", {})
    }
    r = session.post(f"{BASE_URL}/interactions/edit", json=edit_payload)
    print_response("POST /api/interactions/edit", r)
    
    # 3. Test GET /api/hcp/history/{hcp_name}
    print("\n[3] Testing GET /api/hcp/history/Smith...")
    r = session.get(f"{BASE_URL}/hcp/history/Smith")
    print_response("GET /api/hcp/history/Smith", r)
    
    # 4. Test GET /api/hcp/profile/{hcp_name}
    print("\n[4] Testing GET /api/hcp/profile/Smith...")
    r = session.get(f"{BASE_URL}/hcp/profile/Smith")
    print_response("GET /api/hcp/profile/Smith", r)
    
    # 5. Test POST /api/followups/recommend
    print("\n[5] Testing POST /api/followups/recommend...")
    recommend_payload = {
        "current_form_state": last_state.get("current_form_state", {})
    }
    r = session.post(f"{BASE_URL}/followups/recommend", json=recommend_payload)
    print_response("POST /api/followups/recommend", r)

if __name__ == "__main__":
    test_endpoints()
