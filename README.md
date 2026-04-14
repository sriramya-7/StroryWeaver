# 📖 AI-Powered Story Weaver

A beginner-friendly app where you and an AI take turns writing a story together!

We built this project to be **simple to read, easy to modify, and fun to use**. It uses `Streamlit` (a tool to build web apps using only pure Python) and the `Groq` API to make the AI reply incredibly fast.

## ✨ Features

- **Perfect Memory:** The AI remembers the entire story history, including characters and plot points.
- **Story Branches:** Need ideas? Click *"Give Me Choices"* to have the AI suggest 3 different paths. Click one, and the story continues!
- **Easy Adjustments:** Use the sidebar to pick your Genre, set the opening hook, and slide the **Creativity (Temperature)** bar up or down.
- **Friendly Error Messages:** If the free API reaches its limits, the app politely asks you to wait instead of crashing.
- **Bonus -> Export to Markdown:** Download your finished story as a clean text file to read or share later.
- **Bonus -> Undo Button:** Did the AI write something you didn't like? Just click "Undo Last Turn" to erase it and try again.

---

## 🚀 Setup Instructions

1. **Install Python**: Make sure you have Python installed on your computer.
2. **Install Requirements**:
   Open your terminal (or command prompt) in the project folder and run:
   ```bash
   pip install -r requirements.txt
   ```
3. **Add Your API Key**:
   - Create a file named `.env` in the main folder.
   - Go to [Groq's website](https://console.groq.com/) to get a free API key.
   - Add your key to the `.env` file like this:
     ```
     GROQ_API_KEY="your_api_key_here"
     ```
4. **Start the App!**:
   Run this command to open the application in your web browser:
   ```bash
   streamlit run app.py
   ```

---

## 🏗️ Project Architecture (Folder Layout)

To make the code incredibly easy for beginners to understand, we split the project into separate, focused files instead of putting everything into one massive, messy script:

```text
StoryWeaver/
├── src/
│   ├── llm.py        # Logic for connecting to the Groq AI
│   ├── prompts.py    # The hidden instructions/rules we give the AI
│   └── state.py      # Sets up the memory so the app doesn't forget the story
├── app.py            # The main file (creates the buttons, text boxes, and layout)
├── requirements.txt  # List of python packages to install
├── .env              # Your secret passwords and keys (hidden file)
└── README.md         # The guide you are reading right now!
```

---

## 🧠 Technical Overview & Tradeoffs

### The AI Model Used
We used **Groq** to run the `llama-3.3-70b-versatile` model. Because Streamlit refreshes the screen every time you click a button, using a very fast provider like Groq keeps the website feeling smooth and responsive so you aren't waiting on the AI.

### Our Instructions to the AI
**The Main Rulebook (System Prompt):**
```text
You are a masterful collaborative storyteller. Continue the story in the {genre} genre while staying 100% consistent with all previous events, character personalities, and world rules. Never contradict earlier parts of the story. Write in vivid but concise third-person narrative. Keep the tone engaging and fun. Do NOT include commentary, do NOT talk to the user, just output exactly the story text.
```

**Brainstorming Instructions (For "Give Me Choices"):**
```text
Give me exactly 3 distinct, short options (1 sentence each) for what happens next. Format as a numbered bullet list. Do NOT write the story segment itself.
```

### Memory Strategy: How does the AI remember the story?
Streamlit usually forgets everything when a button is clicked. 
- **Solution:** We used a built-in feature called `st.session_state` to safely store the list of messages (`[{"role": "user", ...}, {"role": "assistant", ...}]`). 
- **How it works:** Every single time the AI takes a turn, we send the *entire story history* to it. Because it reads the story from chapter 1 every single time, it never forgets characters or earlier events!

### What Didn't Work Well At First?
- **The Issue:** When we first built the "Give Me Choices" feature, we accidentally saved the AI's bullet-point suggestions into the main story memory. A few turns later, the AI got confused and thought it was supposed to write bullet points instead of a normal book!
- **The Fix:** We created a "temporary memory list" just for brainstorming. Now, the AI gives you 3 choices from the temporary memory, but only your *final selection* is permanently saved to the master storybook. 

### What Would We Improve Next?
If we had more time to work on this, we would build:
1. **Story Summarization:** AI models have limits on how much text they can read at once. For very long books, we would add code to continuously summarize the middle chapters so the memory list doesn't get too large.
2. **Character Tracking Tracker:** We could instruct the AI to automatically pick out character names and descriptions and print them on the sidebar, acting like an interactive wiki dictionary for the players!
