import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# 1. Load the API key securely from the system environment
API_KEY = os.getenv("GROQ_API_KEY")

# 2. Create the connection (client) to Groq
if API_KEY:
    client = Groq(api_key=API_KEY)
else:
    client = None

def is_client_connected():
    """Check if the Groq API key was found and connected properly."""
    return client is not None

def generate_response(prompt_messages, creativity_temp):
    """
    Sends the story history to the AI and safely waits for the response.
    We wrap this in a 'try/except' block so that if the Free API hits a limit,
    it shows a nice error message instead of crashing the whole app.
    """
    import streamlit as st # Only import st for error popups
    
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=prompt_messages,
            temperature=creativity_temp,
            max_tokens=300
        )
        # Return the actual text string the AI wrote
        return response.choices[0].message.content
        
    except Exception as e:
        error_msg = str(e).lower()
        if "rate limit" in error_msg or "429" in error_msg:
            st.error("⏳ Rate limit reached! Open-source tiers can be strict. Please wait 10 seconds and try again.")
        else:
            st.error(f"❌ API Error: {str(e)}")
        return None
