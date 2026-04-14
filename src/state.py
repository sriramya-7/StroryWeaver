import streamlit as st

def initialize_session_state():
    """
    Sets up the initial 'memory' variables in Streamlit.
    We need this because Streamlit normally forgets everything every time a button is clicked.
    """
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "options" not in st.session_state:
        st.session_state.options = []

def get_story_markdown():
    """
    Bonus Feature: Formats the raw story data into clean Markdown so the user can download it.
    We filter out all the hidden AI system commands, so it only reads as a pure story book!
    """
    text = f"# {st.session_state.get('story_title', 'Untitled Story')}\n\n"
    
    for m in st.session_state.messages:
        if m["role"] == "assistant":
            # This is the story text written by the AI
            text += f"{m['content']}\n\n"
            
        elif m["role"] == "user" and "Start the story" not in m["content"] and "Continue the story naturally" not in m["content"]:
            # Capture manual user contributions, cleaning up hidden prompt instructions
            clean_cmd = m['content'].replace("Now continue the story from here.", "")
            clean_cmd = clean_cmd.replace("I choose this path:", "").strip()
            
            if clean_cmd:
                text += f"***> {clean_cmd}***\n\n"
                
    return text
