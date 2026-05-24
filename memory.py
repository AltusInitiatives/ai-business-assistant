import json
import os
from datetime import datetime

CONVERSATIONS_DIR = "data/conversations"

def load_conversation(session_id: str) -> list:
    """Load conversation history for a session."""
    path = f"{CONVERSATIONS_DIR}/{session_id}.json"
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return []

def save_conversation(session_id: str, messages: list) -> None:
    """Save conversation history for a session."""
    path = f"{CONVERSATIONS_DIR}/{session_id}.json"
    with open(path, "w") as f:
        json.dump(messages, f, indent=2)

def clear_conversation(session_id: str) -> None:
    """Clear conversation history for a session."""
    path = f"{CONVERSATIONS_DIR}/{session_id}.json"
    if os.path.exists(path):
        os.remove(path)