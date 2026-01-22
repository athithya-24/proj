import json
from db.database import add_booking
from tools import send_email_confirmation

REQUIRED_FIELDS = ["name", "email", "phone", "booking_type", "date", "time"]

def handle_booking_conversation(llm, user_input, session_state):
    # 1. Check if we are already confirming
    if session_state.get("booking_stage") == "confirm":
        if "yes" in user_input.lower():
            # Save to DB
            data = session_state["booking_data"]
            bid = add_booking(data["name"], data["email"], data["phone"], 
                              data["booking_type"], data["date"], data["time"])
            send_email_confirmation(data["name"], data["email"], str(bid))
            
            # Reset
            session_state["booking_stage"] = None
            session_state["booking_data"] = {}
            return f"Booking Confirmed! Your Booking ID is #{bid}. A confirmation email has been sent."
        else:
            session_state["booking_stage"] = None
            return "Booking cancelled."

    # 2. Extract Details using LLM
    current_data = session_state.get("booking_data", {})
    
    prompt = f"""
    Extract booking details from the user input. Return JSON only.
    Existing Data: {json.dumps(current_data)}
    User Input: "{user_input}"
    Fields needed: name, email, phone, booking_type, date (YYYY-MM-DD), time.
    If a field is missing, leave it null.
    """
    
    try:
        response = llm.invoke(prompt).content
        # Basic cleanup to ensure JSON
        extracted = json.loads(response.strip().replace("```json", "").replace("```", ""))
        
        # Merge new data
        for key, val in extracted.items():
            if val and val != "null":
                current_data[key] = val
        
        session_state["booking_data"] = current_data
        
        # 3. Check for missing fields
        missing = [field for field in REQUIRED_FIELDS if field not in current_data]
        
        if missing:
            return f"I need a few more details: {', '.join(missing)}."
        else:
            session_state["booking_stage"] = "confirm"
            return f"Please confirm: {json.dumps(current_data, indent=2)}. Type 'Yes' to proceed."
            
    except Exception as e:
        return f"Sorry, I didn't catch that. Could you repeat the details? (Error: {str(e)})"