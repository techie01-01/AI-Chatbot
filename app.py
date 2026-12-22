"""
app.py — Main Flask server for the Local AI Chatbot.

Run with:  python app.py
Then open: http://127.0.0.1:5000

Routes:
    GET  /            -> serves the chat page (templates/index.html)
    POST /api/chat    -> takes {"message": "..."} and returns {"reply": "..."}
    GET  /api/models  -> lists models available in Ollama
    GET  /api/health  -> checks if Ollama / MAX is reachable
    POST /api/clear   -> clears conversation memory
"""

import os

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

from chatbot.llm_client import get_client
from chatbot.memory import ConversationMemory

# Load settings from .env (falls back to defaults below)
load_dotenv()

app = Flask(__name__)

# One shared memory object for the whole session
memory = ConversationMemory(max_messages=10)

# One shared LLM client (Ollama or MAX, based on .env)
client = get_client()


@app.route("/")
def home():
    """Serve the chat page."""
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    """Receive a user message, ask the LLM, return the reply."""
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"error": "Message is empty"}), 400

    # Optional settings sent from the UI
    model = data.get("model") or None
    temperature = data.get("temperature", 0.7)

    # Save user message to memory
    memory.add("user", user_message)

    # Ask the LLM (with conversation history for context)
    result = client.chat(
        messages=memory.get_messages(),
        model=model,
        temperature=temperature,
    )

    # Save the reply to memory and return it
    memory.add("assistant", result["reply"])
    return jsonify(result)


@app.route("/api/models")
def models():
    """List models installed in Ollama (used by the model dropdown)."""
    return jsonify(client.list_models())


@app.route("/api/health")
def health():
    """Check whether the LLM backend is reachable."""
    return jsonify(client.health())


@app.route("/api/clear", methods=["POST"])
def clear():
    """Clear conversation memory (New Chat button)."""
    memory.clear()
    return jsonify({"status": "cleared"})


if __name__ == "__main__":
    host = os.getenv("FLASK_HOST", "127.0.0.1")
    port = int(os.getenv("FLASK_PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "True").lower() == "true"

    print("=" * 55)
    print("  AI Chatbot (Local) — MAX + Open-Source LLM")
    print("=" * 55)
    print(f"  Open in browser : http://{host}:{port}")
    print(f"  LLM provider    : {os.getenv('LLM_PROVIDER', 'ollama')}")
    print(f"  Model           : {os.getenv('OLLAMA_MODEL', 'llama3.2')}")
    print("  Press CTRL+C to stop")
    print("=" * 55)

    app.run(host=host, port=port, debug=debug)
