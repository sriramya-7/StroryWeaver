"""
This file stores all the complex instructions we give to the AI "behind the scenes".
Keeping these in a separate file makes the main app code much cleaner!
"""

def get_system_prompt(genre):
    """
    The master rulebook for the AI. It sets the behavior, genre, and tone.
    """
    return (
        f"You are a masterful collaborative storyteller. Continue the story in the {genre} genre while staying "
        "100% consistent with all previous events, character personalities, and world rules. "
        "Never contradict earlier parts of the story. Write in vivid but concise third-person narrative. "
        "Keep the tone engaging and fun. Do NOT include commentary, do NOT talk to the user, just output exactly the story text."
    )

def get_kickoff_prompt(hook):
    """
    The very first instruction we send to start the story.
    """
    return f"Start the story directly based on this hook: {hook}. Write a vivid opening paragraph of around 150-250 words."

# Static instruction used when we click "Give Me Choices"
OPTIONS_BRAINSTORM_PROMPT = "Give me exactly 3 distinct, short options (1 sentence each) for what happens next. Format as a numbered bullet list. Do NOT write the story segment itself."
