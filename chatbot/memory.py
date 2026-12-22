"""
memory.py — Short-term conversation memory.

Keeps the last N messages so the chatbot remembers the context of the
conversation (e.g. if you ask "what did I just ask?", it can answer).

Why limit it? LLMs have a context window — sending the entire history
forever would eventually be too long and slow. Keeping the last 10
messages is a good balance for a mini project.
"""


class ConversationMemory:
    def __init__(self, max_messages: int = 10):
        self.max_messages = max_messages
        self.messages = []  # list of {"role": "user"/"assistant", "content": "..."}

    def add(self, role: str, content: str):
        """Add a message and trim old ones if needed."""
        self.messages.append({"role": role, "content": content})
        # Keep only the most recent messages
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]

    def get_messages(self):
        """Return a copy of the history (safe to modify by caller)."""
        return list(self.messages)

    def clear(self):
        """Reset the conversation (New Chat button)."""
        self.messages = []
