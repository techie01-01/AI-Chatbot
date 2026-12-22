"""
llm_client.py — Talks to the local LLM.

Supports two backends (selected via LLM_PROVIDER in .env):

1. OLLAMA (default) — runs open-source models like Llama 3.2, Mistral, Phi-3
   Docs: https://github.com/ollama/ollama/blob/main/docs/api.md

2. MAX (IBM Model Asset eXchange) — Docker containers serving pretrained
   models via REST API. Set LLM_PROVIDER=max and MAX_URL to the container.

Both clients expose the same 3 methods:
    chat(messages, model, temperature) -> {"reply": "...", "provider": "..."}
    list_models()                      -> {"models": [...], "provider": "..."}
    health()                           -> {"status": "ok"/"offline", ...}

If the backend is not running, chat() returns a friendly "demo mode"
message instead of crashing — so the UI still works for demos/viva.
"""

import os

import requests

from chatbot.prompts import SYSTEM_PROMPT


# ---------------------------------------------------------------------------
# Ollama client
# ---------------------------------------------------------------------------
class OllamaClient:
    def __init__(self):
        self.base_url = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
        self.default_model = os.getenv("OLLAMA_MODEL", "llama3.2")
        self.timeout = 120  # seconds — LLMs can be slow on first run

    def chat(self, messages, model=None, temperature=0.7):
        """Send conversation history to Ollama and return its reply."""
        payload = {
            "model": model or self.default_model,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + messages,
            "stream": False,
            "options": {"temperature": float(temperature)},
        }
        try:
            res = requests.post(
                f"{self.base_url}/api/chat", json=payload, timeout=self.timeout
            )
            res.raise_for_status()
            reply = res.json().get("message", {}).get("content", "").strip()
            return {"reply": reply, "provider": "ollama", "model": payload["model"]}
        except requests.exceptions.ConnectionError:
            return self._offline_reply()
        except requests.exceptions.RequestException as exc:
            return {"reply": f"⚠️ Ollama error: {exc}", "provider": "ollama"}

    def list_models(self):
        """List models installed via `ollama pull`."""
        try:
            res = requests.get(f"{self.base_url}/api/tags", timeout=5)
            res.raise_for_status()
            names = [m["name"] for m in res.json().get("models", [])]
            return {"models": names, "provider": "ollama"}
        except requests.exceptions.RequestException:
            return {"models": [self.default_model], "provider": "ollama"}

    def health(self):
        try:
            res = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return {"status": "ok" if res.ok else "offline", "provider": "ollama"}
        except requests.exceptions.RequestException:
            return {"status": "offline", "provider": "ollama"}

    @staticmethod
    def _offline_reply():
        return {
            "reply": (
                "🤖 **Ollama is not running (demo mode).**\n\n"
                "To get real AI replies:\n"
                "1. Install Ollama from https://ollama.com/download\n"
                "2. Run: `ollama pull llama3.2`\n"
                "3. Restart this app (`python app.py`)\n\n"
                "Your message was received — the UI and backend are working! ✅"
            ),
            "provider": "ollama",
            "demo": True,
        }


# ---------------------------------------------------------------------------
# IBM MAX client
# ---------------------------------------------------------------------------
class MAXClient:
    """
    Client for an IBM MAX model container.

    MAX containers expose a REST endpoint (usually /model/predict).
    Example: docker run -p 5000:5000 ibmmax/text-classifier
    """

    def __init__(self):
        self.url = os.getenv("MAX_URL", "http://localhost:5000/model/predict")
        self.timeout = 120

    def chat(self, messages, model=None, temperature=0.7):
        # MAX models expect a single text input — use the last user message
        text = messages[-1]["content"] if messages else ""
        try:
            res = requests.post(
                self.url, json={"text": text}, timeout=self.timeout
            )
            res.raise_for_status()
            data = res.json()
            # MAX responses vary by model; handle common shapes
            reply = (
                data.get("prediction")
                or data.get("generated_text")
                or data.get("response")
                or str(data)
            )
            if isinstance(reply, list):
                reply = reply[0] if reply else ""
            return {"reply": str(reply), "provider": "max"}
        except requests.exceptions.ConnectionError:
            return {
                "reply": (
                    "🤖 **MAX container is not running.**\n\n"
                    "Start it with Docker, e.g.:\n"
                    "`docker run -p 5000:5000 ibmmax/<model-name>`\n"
                    "Then set MAX_URL in .env and restart the app."
                ),
                "provider": "max",
                "demo": True,
            }
        except requests.exceptions.RequestException as exc:
            return {"reply": f"⚠️ MAX error: {exc}", "provider": "max"}

    def list_models(self):
        return {"models": ["max-container"], "provider": "max"}

    def health(self):
        try:
            res = requests.get(self.url.replace("/model/predict", "/version"),
                               timeout=5)
            return {"status": "ok" if res.ok else "offline", "provider": "max"}
        except requests.exceptions.RequestException:
            return {"status": "offline", "provider": "max"}


# ---------------------------------------------------------------------------
# Factory — pick the right client based on .env
# ---------------------------------------------------------------------------
def get_client():
    provider = os.getenv("LLM_PROVIDER", "ollama").lower()
    if provider == "max":
        return MAXClient()
    return OllamaClient()
