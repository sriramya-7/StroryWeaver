import streamlit as st
from dotenv import load_dotenv

# --- Import our custom logic from the 'src' folder ---
from src.llm import is_client_connected, generate_response
from src.prompts import get_system_prompt, get_kickoff_prompt, OPTIONS_BRAINSTORM_PROMPT
from src.state import initialize_session_state, get_story_markdown

# ------------------------------------------------------------------
# 1. SETUP & CONFIGURATION
# ------------------------------------------------------------------
load_dotenv()
st.set_page_config(page_title="Story Weaver", page_icon="📖", layout="centered")

if not is_client_connected():
    st.error("⚠️ **Groq API key not found!** Please set GROQ_API_KEY in your `.env` file.")
    st.stop()

# Load memory so the AI remembers the story
initialize_session_state()

# ------------------------------------------------------------------
# 2. SIDEBAR: STORY SETUP & CONTROLS
# ------------------------------------------------------------------
st.sidebar.header("⚙️ Story Setup")
story_title = st.sidebar.text_input("Story Title", "The Lost Artifact")
genre = st.sidebar.selectbox("Genre", ["Fantasy", "Sci-Fi", "Mystery", "Romance", "Horror", "Comedy"])
hook = st.sidebar.text_area("Initial Hook / Setting", "An explorer finds a strange map in an antique shop.")

st.sidebar.divider()
st.sidebar.subheader("AI Controls")
temperature = st.sidebar.slider("Creativity (Temperature)", min_value=0.0, max_value=1.5, value=0.7, step=0.1)

st.sidebar.divider()

if st.sidebar.button("🚀 Start New Story", use_container_width=True):
    # Reset everything to start fresh
    st.session_state.story_title = story_title
    st.session_state.options = []
    
    # Load our detailed instructions from src/prompts.py
    sys_prompt = get_system_prompt(genre)
    user_prompt = get_kickoff_prompt(hook)
    
    st.session_state.messages = [
        {"role": "system", "content": sys_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    # Send our kickoff prompt to the Groq AI
    with st.spinner("Writing the opening..."):
        ai_text = generate_response(st.session_state.messages, temperature)
        if ai_text:
            st.session_state.messages.append({"role": "assistant", "content": ai_text})

# ------------------------------------------------------------------
# 3. MAIN STORYBOARD VIEW
# ------------------------------------------------------------------
st.title("📖 AI-Powered Story Weaver")

if not st.session_state.messages:
    # If there is no story yet, show a helpful message
    st.info("👈 Use the sidebar to configure your settings and click **Start New Story**.")
else:
    # Show the current Story Title and Rules
    if "story_title" in st.session_state:
        title = st.session_state.story_title
    else:
        title = "Untitled Story"
        
    col_a, col_b = st.columns([3, 1])
    with col_a:
        st.subheader(title)
    with col_b:
        st.caption(f"**Genre**: {genre} | **Temp**: {temperature}")

    st.markdown("---")

    # Loop through the memory and print out the story onto the screen
    for msg in st.session_state.messages:
        if msg["role"] == "assistant":
            st.write(msg["content"])
            
        elif msg["role"] == "user" and "Start the story directly" not in msg["content"] and "Give me exactly 3" not in msg["content"]:
            # Only display the parts of the prompt that the user manually typed
            clean_text = msg['content'].replace("Now continue the story from here.", "")
            clean_text = clean_text.replace("I choose this path:", "").strip()
            if clean_text:
                st.markdown(f"***> {clean_text}***")

    st.markdown("---")
    
    # ------------------------------------------------------------------
    # 4. USER INTERACTIONS (Taking Turns)
    # ------------------------------------------------------------------
    st.subheader("Your Turn!")
    user_addition = st.text_area("Add your own sentence or paragraph (optional):", height=100)

    # 3 Buttons laid out nicely across the screen
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("✨ Continue with AI", use_container_width=True):
            st.session_state.options = [] # hide options panel
            
            if user_addition.strip():
                st.session_state.messages.append({"role": "user", "content": user_addition})
                st.session_state.messages.append({"role": "user", "content": "Now continue the story from here."})
            else:
                st.session_state.messages.append({"role": "user", "content": "Continue the story naturally from where we left off. Write 1-2 paragraphs."})
                
            with st.spinner("The AI is continuing..."):
                new_text = generate_response(st.session_state.messages, temperature)
                if new_text:
                    st.session_state.messages.append({"role": "assistant", "content": new_text})
                else:
                    st.session_state.messages.pop()  # Remove failed prompt
            st.rerun()

    with col2:
        if st.button("💡 Give Me Choices", use_container_width=True):
            st.session_state.options = []
            
            # Form a temporary memory array so we don't pollute the actual story history
            temp_context = st.session_state.messages.copy()
            if user_addition.strip():
                temp_context.append({"role": "user", "content": user_addition})
            
            temp_context.append({
                "role": "user", 
                "content": OPTIONS_BRAINSTORM_PROMPT
            })
            
            with st.spinner("Brainstorming options..."):
                options_text = generate_response(temp_context, max(0.8, temperature))
                if options_text:
                    st.session_state.options = []
                    for opt in options_text.split('\n'):
                        if opt.strip() != "":
                            st.session_state.options.append(opt)
            st.rerun()

    with col3:
        # Bonus Feature (Undo)
        if len(st.session_state.messages) > 2: # Keep the initial setup intact
            if st.button("⏪ Undo Last Turn", use_container_width=True):
                if st.session_state.messages[-1]["role"] == "assistant":
                    st.session_state.messages.pop()
                    
                # Erase the user's prompt that caused that response
                # (We check length > 2 so we don't delete the initial story setup!)
                if len(st.session_state.messages) > 2:
                    if st.session_state.messages[-1]["role"] == "user":
                        st.session_state.messages.pop()
                
                st.session_state.options = []
                st.rerun()

    # ------------------------------------------------------------------
    # 5. BRANCHING SELECTIONS
    # ------------------------------------------------------------------
    # If the user clicked "Give Me Choices", surface those generated options as actionable buttons
    if st.session_state.options:
        st.info("### What should happen next? Choose a path:")
        
        for i, option in enumerate(st.session_state.options):
            if st.button(option, key=f"opt_btn_{i}", use_container_width=True):
                
                # Lock in the chosen branch logically into memory
                st.session_state.messages.append({
                    "role": "user", 
                    "content": f"I choose this path: {option}. Now write the story segment focusing on this choice."
                })
                st.session_state.options = [] 
                
                with st.spinner("Writing your selection..."):
                    branch_text = generate_response(st.session_state.messages, temperature)
                    if branch_text:
                        st.session_state.messages.append({"role": "assistant", "content": branch_text})
                st.rerun()

    # ------------------------------------------------------------------
    # 6. EXPORTING
    # ------------------------------------------------------------------
    st.divider()
    st.download_button(
        "📥 Export Story to Markdown", 
        data=get_story_markdown(), 
        file_name="my_story.md", 
        mime="text/markdown"
    )
