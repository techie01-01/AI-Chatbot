<div align="center">

![Local AI Chatbot Banner](docs/images/banner.svg)

# 🤖 Local AI Chatbot — MAX + Open-Source LLM

**A private, offline-first AI chat application that runs 100% on your own machine — no cloud, no API keys, and zero data leaving your device.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0.3-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-2ecc71?style=for-the-badge&logo=ollama&logoColor=white)](https://ollama.com/)
[![IBM MAX](https://img.shields.io/badge/IBM%20MAX-Docker%20Ready-54a0ff?style=for-the-badge&logo=docker&logoColor=white)](https://developer.ibm.com/exchanges/models/)
[![Privacy](https://img.shields.io/badge/Privacy-100%25%20Offline-6c5ce7?style=for-the-badge)](#)
[![License](https://img.shields.io/badge/License-Educational-9aa3b8?style=for-the-badge)](#-license)

[Features](#-key-features) • [UI Preview](#-interface-preview) • [Architecture](#%EF%B8%8F-system-architecture) • [Quick Start](#-quick-start) • [Configuration](#%EF%B8%8F-configuration) • [API Reference](#-rest-api-reference) • [IBM MAX Mode](#-ibm-max-mode-docker) • [Troubleshooting](#-troubleshooting)

</div>

---

## 📖 Overview

**Local AI Chatbot** is a lightweight, full-stack web application built with **Python (Flask)** and a modern dark-theme **HTML/CSS/JavaScript** frontend. It connects directly to open-source Large Language Models (such as **Llama 3.2**, **Mistral**, **Phi-3**, or **Gemma 2**) served locally through **Ollama**, and includes built-in support for **IBM MAX (Model Asset eXchange)** Docker containers.

Built with a clean, modular architecture, the codebase is easy to extend and includes a **graceful demo fallback** so the UI works reliably even if no model server is currently running.

---

## ✨ Key Features

- **🔒 100% Private & Offline** — All prompts, context history, and model inference stay strictly on `localhost`. No internet or API keys required after downloading a model.
- **🧠 Conversation Memory** — Remembers the last 10 messages via a sliding context window (`ConversationMemory`), enabling natural multi-turn follow-up questions.
- **🔄 Dynamic Model Switching** — Automatically fetches every model installed in Ollama (`GET /api/models`) and lets you switch models from the sidebar dropdown.
- **🎛️ Creativity (Temperature) Control** — Live temperature slider (`0.0` to `1.0`) to tune responses from deterministic/factual to creative.
- **🔌 Dual Backend Architecture** — Swap between **Ollama** and **IBM MAX** Docker containers with a single `.env` setting (`LLM_PROVIDER=ollama` or `max`).
- **🛡️ Graceful Demo Mode** — If Ollama or MAX is offline, the app catches connection errors and returns a helpful setup guide instead of crashing.
- **💻 Rich Dark Chat UI** — Responsive ChatGPT-style interface featuring live LLM health status, clickable starter prompt chips, animated typing dots, keyboard shortcuts (`Enter` / `Shift+Enter`), and XSS-safe Markdown rendering (fenced code blocks, inline code, and bold text).

---

## 🖥️ Interface Preview

![Local AI Chatbot Web UI Preview](docs/images/ui-preview.svg)

### UI Controls at a Glance

| Control | Location | Behavior |
|---------|----------|----------|
| **＋ New Chat** | Sidebar (top) | Calls `POST /api/clear` to wipe server-side memory and reset the chat feed |
| **Model Dropdown** | Sidebar settings | Populated from `/api/models`; overrides default model per request |
| **Creativity Slider** | Sidebar settings | Adjusts LLM sampling `temperature` from `0.0` (precise) to `1.0` (creative) |
| **Live Health Indicator** | Sidebar settings | Queries `/api/health` on load — green dot when online, red dot in demo mode |
| **Suggestion Chips** | Welcome screen | One-click starter prompts to test explanations, code generation, and lists |
| **Auto-Growing Composer** | Bottom input bar | `Enter` sends message; `Shift + Enter` inserts a newline |

---

## 🏗️ System Architecture

![Local AI Chatbot System Architecture](docs/images/architecture.svg)

### End-to-End Message Lifecycle

![End-to-End Message Lifecycle](docs/images/request-flow.svg)

<details>
<summary><b>View Interactive Sequence Diagram (Mermaid)</b></summary>

```mermaid
sequenceDiagram
    actor User
    participant UI as Browser UI (script.js)
    participant Flask as Flask Server (app.py)
    participant Mem as ConversationMemory
    participant Client as LLM Client (llm_client.py)
    participant Engine as Ollama / IBM MAX

    User->>UI: Types message & presses Enter
    UI->>UI: Render user bubble + typing dots
    UI->>Flask: POST /api/chat {message, model, temperature}
    Flask->>Mem: memory.add("user", message)
    Flask->>Client: chat(messages=memory.get_messages(), model, temperature)
    Client->>Engine: POST /api/chat (with SYSTEM_PROMPT + last 10 msgs)
    alt Backend Online
        Engine-->>Client: Generated reply
    else Backend Offline
        Client-->>Client: Generate graceful demo-mode fallback reply
    end
    Client-->>Flask: {reply, provider, model}
    Flask->>Mem: memory.add("assistant", reply)
    Flask-->>UI: 200 OK JSON response
    UI->>UI: Hide typing dots & render Markdown bubble
```

</details>

---

## 🧰 Tech Stack & Supported Models

### Core Stack

| Layer | Technology | Role |
|-------|------------|------|
| **Frontend** | HTML5, CSS3, Vanilla JS | Responsive dark-mode chat interface, Markdown parser, Fetch API client |
| **Backend** | Python 3.10+, Flask `3.0.3` | Web server, template rendering, REST API endpoints |
| **HTTP Client** | `requests 2.32.3` | Communicates with Ollama / IBM MAX REST APIs |
| **Config** | `python-dotenv 1.0.1` | Loads environment overrides from `.env` |
| **Local LLM Engine** | Ollama (Default) | Manages and serves local open-source LLMs |
| **Enterprise Alt** | IBM MAX + Docker (Optional) | Serves containerized pretrained AI models via REST |

### Recommended Open-Source Models (Ollama)

| Model | Pull Command | Approx. Size | Min. RAM | Best For |
|-------|--------------|--------------|----------|----------|
| **Llama 3.2 (Default)** | `ollama pull llama3.2` | ~2.0 GB | 8 GB | Fast, lightweight general assistant & coding |
| **Phi-3** | `ollama pull phi3` | ~2.3 GB | 8 GB | Strong reasoning on modest laptop hardware |
| **Mistral** | `ollama pull mistral` | ~4.1 GB | 8–16 GB | High-quality writing & technical explanations |
| **Gemma 2** | `ollama pull gemma2` | ~5.4 GB | 16 GB | Rich instruction following & structured output |

---

## 📁 Project Structure

```text
ai-chatbot-local/
├── app.py                     # Main Flask server & REST routes
├── requirements.txt           # Pinned Python dependencies
├── .env.example               # Template for local environment configuration
├── .gitignore                 # Excludes venv/, .env, __pycache__/
├── run.bat                    # One-click Windows launcher
├── run.sh                     # One-click macOS / Linux launcher
├── README.md                  # Full project documentation (this file)
│
├── chatbot/                   # Modular backend package
│   ├── __init__.py
│   ├── llm_client.py          # OllamaClient, MAXClient, get_client() factory & demo fallback
│   ├── memory.py              # ConversationMemory (10-message sliding window)
│   └── prompts.py             # SYSTEM_PROMPT defining bot personality & tone
│
├── templates/
│   └── index.html             # Single-page chat UI template
│
├── static/
│   ├── css/
│   │   └── style.css          # Dark theme, responsive sidebar, typing animations
│   └── js/
│       └── script.js          # Chat submission, Markdown renderer, health & model fetch
│
└── docs/
    └── images/                # Vector assets embedded in this README
        ├── banner.svg
        ├── ui-preview.svg
        ├── architecture.svg
        └── request-flow.svg
```

---

## 📋 Prerequisites

| Requirement | Minimum / Recommended | Download |
|-------------|-----------------------|----------|
| **Hardware** | 8 GB RAM (16 GB recommended), 10 GB free disk space | — |
| **Python** | Python 3.10+ | [python.org/downloads](https://www.python.org/downloads/) |
| **Ollama** | Latest release (runs local LLM service on port `11434`) | [ollama.com/download](https://ollama.com/download) |
| **Editor** | VS Code with Python extension (recommended) | [code.visualstudio.com](https://code.visualstudio.com/) |
| **Docker Desktop** | *Optional — only required for IBM MAX Mode* | [docker.com](https://www.docker.com/products/docker-desktop/) |

---

## 🚀 Quick Start

### Step 1 — Install Ollama & Download a Model

1. Download and install **Ollama** from [ollama.com/download](https://ollama.com/download).
2. Verify Ollama is running (check your system tray, or run `ollama serve` in a terminal).
3. Pull the default model (one-time ~2 GB download):

```powershell
ollama pull llama3.2
```

4. Quick sanity test:

```powershell
ollama run llama3.2 "Hello! Introduce yourself in one sentence."
```

---

### Step 2 — Run the Chatbot

#### Option A: One-Click Launcher (Fastest)

- **Windows:** Double-click `run.bat` (or run `.\run.bat` in PowerShell). It automatically creates `venv/`, installs packages, creates `.env` from `.env.example`, and starts Flask.
- **macOS / Linux:**
  ```bash
  chmod +x run.sh
  ./run.sh
  ```

#### Option B: Manual Setup (Windows PowerShell / VS Code)

```powershell
# 1. Create and activate virtual environment
python -m venv venv
.\venv\Scripts\activate

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Create your local .env configuration (optional — defaults work out of the box)
copy .env.example .env

# 4. Launch the Flask server
python app.py
```

#### Option C: Manual Setup (macOS / Linux)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

---

### Step 3 — Open in Browser

Visit **[http://127.0.0.1:5000](http://127.0.0.1:5000)** in your browser.

```text
=======================================================
  AI Chatbot (Local) — MAX + Open-Source LLM
=======================================================
  Open in browser : http://127.0.0.1:5000
  LLM provider    : ollama
  Model           : llama3.2
  Press CTRL+C to stop
=======================================================
```

---

## ⚙️ Configuration

Copy `.env.example` to `.env` to customize settings. If `.env` does not exist, the app automatically falls back to the defaults below:

| Variable | Default Value | Description |
|----------|---------------|-------------|
| `LLM_PROVIDER` | `ollama` | Active LLM backend: `ollama` or `max` |
| `OLLAMA_URL` | `http://localhost:11434` | Base URL of the local Ollama server |
| `OLLAMA_MODEL` | `llama3.2` | Default Ollama model tag used when none is selected |
| `MAX_URL` | `http://localhost:5000/model/predict` | Prediction endpoint for an IBM MAX container |
| `FLASK_HOST` | `127.0.0.1` | Host interface bound by the Flask app |
| `FLASK_PORT` | `5000` | Port for the Flask web server |
| `FLASK_DEBUG` | `True` | Enables Flask auto-reload and debug stack traces (`True`/`False`) |

---

## 🐳 IBM MAX Mode (Docker)

If you want to run **IBM MAX (Model Asset eXchange)** containers instead of Ollama:

1. Start a MAX container with Docker — map it to port `5050` (or change `FLASK_PORT`) so it does not conflict with Flask on port `5000`:

```powershell
docker run -it -p 5050:5000 ibmmax/text-classifier
```

2. Update `.env`:

```env
LLM_PROVIDER=max
MAX_URL=http://localhost:5050/model/predict
FLASK_PORT=5000
```

3. Restart the app:

```powershell
python app.py
```

The frontend remains identical — `chatbot/llm_client.py` automatically instantiates `MAXClient` and routes requests to your Docker container.

---

## 📡 REST API Reference

The Flask backend exposes five clean routes:

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET` | `/` | Serves the web chat interface (`templates/index.html`) |
| `POST` | `/api/chat` | Sends a prompt to the active LLM with conversation context |
| `GET` | `/api/models` | Lists available models from Ollama (or `["max-container"]` in MAX mode) |
| `GET` | `/api/health` | Returns backend connectivity status (`ok` or `offline`) |
| `POST` | `/api/clear` | Clears in-memory conversation history |

### Example Requests

#### Send a Chat Message (`POST /api/chat`)

```bash
curl -X POST http://127.0.0.1:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Explain what a local LLM is", "model": "llama3.2", "temperature": 0.7}'
```

**Response (`200 OK`):**
```json
{
  "reply": "A local LLM is a Large Language Model that runs directly on your own computer...",
  "provider": "ollama",
  "model": "llama3.2"
}
```

> Returns `400 Bad Request` with `{"error": "Message is empty"}` if `message` is blank.

#### Check Backend Health (`GET /api/health`)

```bash
curl http://127.0.0.1:5000/api/health
```

**Response (`200 OK`):**
```json
{
  "status": "ok",
  "provider": "ollama"
}
```

#### Clear Conversation Memory (`POST /api/clear`)

```bash
curl -X POST http://127.0.0.1:5000/api/clear
```

**Response (`200 OK`):**
```json
{
  "status": "cleared"
}
```

---

## 🎨 Customization Guide

- **Change Bot Personality:** Edit `SYSTEM_PROMPT` in `chatbot/prompts.py` (e.g., turn it into a Python coding tutor, SQL helper, or interview coach).
- **Adjust Memory Window:** Change `ConversationMemory(max_messages=10)` in `app.py` to retain more or fewer turns of history.
- **Customize Theme Colors:** Modify the CSS custom properties (`--bg`, `--bg-card`, `--accent`, `--green`) at the top of `static/css/style.css`.
- **Edit Starter Chips:** Update the `<button class="chip">` elements inside `templates/index.html`.

---

## 🔧 Troubleshooting

| Issue | Likely Cause | Solution |
|-------|--------------|----------|
| **`'ollama' is not recognized`** | Ollama isn't installed or terminal PATH is stale | Install Ollama, close and reopen VS Code / PowerShell, or add `%LOCALAPPDATA%\Programs\Ollama` to `PATH` |
| **`LLM offline — demo mode`** | Ollama background service isn't running | Open the Ollama desktop app or run `ollama serve` in a terminal |
| **`model not found` error** | Configured model isn't downloaded locally | Run `ollama pull llama3.2` (or select an installed model in the sidebar) |
| **Port `5000` already in use** | Another service (or a MAX container) occupies port `5000` | Change `FLASK_PORT=5001` in `.env` and restart `python app.py` |
| **`'irm' is not recognized`** | PowerShell command pasted into Windows CMD | Run commands inside **PowerShell** instead of Command Prompt |
| **`pip` not recognized** | Python Scripts folder not on `PATH` | Use `py -m pip install -r requirements.txt` or activate `venv` first |
| **Blank page / CSS missing** | Opened `templates/index.html` directly from file explorer | Always run `python app.py` and open `http://127.0.0.1:5000` |

---

## ❓ FAQ & Key Concepts

- **What is a local LLM?** A Large Language Model whose weights are stored and executed on your own hardware (CPU/GPU) instead of a remote cloud API.
- **Why use Ollama?** It packages model downloads, quantization, and an OpenAI/REST-like local server (`localhost:11434`) into a single CLI tool.
- **What is IBM MAX?** IBM's Model Asset eXchange — pre-packaged Docker containers exposing pretrained deep learning models over standard REST endpoints.
- **Why limit conversation memory to 10 messages?** LLMs have finite context windows and compute cost grows with prompt length; a sliding window preserves immediate context while keeping local inference fast.
- **What happens if Ollama is stopped or unavailable?** The client gracefully degrades to Demo Mode so you can still preview the architecture, UI, and Flask routes without crashes.

---

## 🗺️ Future Enhancements

- [ ] **Token Streaming (SSE)** — Stream assistant replies word-by-word in real time
- [ ] **Persistent Chat History** — Save and reload multiple chat sessions with SQLite
- [ ] **Document Q&A (RAG)** — Upload PDFs/notes and query them locally using embeddings
- [ ] **Voice Input & Output** — Local speech-to-text (Whisper) and text-to-speech
- [ ] **Full Markdown + Syntax Highlighting** — Support tables, links, and Highlight.js
- [ ] **Containerized Deployment** — `Dockerfile` & `docker-compose.yml` for one-command stack startup

---

## 📄 License

This project is released for **educational and learning purposes**. Open-source models used via Ollama (such as Llama 3.2, Mistral, Phi-3, and Gemma 2) remain subject to their respective upstream model licenses.
