/* ============================================================
   script.js — Browser logic for the Local AI Chatbot
   Handles: sending messages, rendering bubbles, typing dots,
   model list, health status, and the New Chat button.
   ============================================================ */

const messagesEl = document.getElementById("messages");
const form = document.getElementById("chatForm");
const input = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const modelSelect = document.getElementById("modelSelect");
const tempRange = document.getElementById("tempRange");
const tempValue = document.getElementById("tempValue");
const statusDot = document.getElementById("statusDot");
const statusText = document.getElementById("statusText");

/* ---------- Helpers ---------- */

// Escape HTML so user text can't break the page
function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

// Very small Markdown renderer: code blocks, inline code, bold
function renderMarkdown(text) {
  let html = escapeHtml(text);
  html = html.replace(/```(\w*)\n([\s\S]*?)```/g, "<pre><code>$2</code></pre>");
  html = html.replace(/`([^`]+)`/g, "<code>$1</code>");
  html = html.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  return html;
}

function addMessage(role, text) {
  // Remove the welcome screen on first message
  const welcome = document.getElementById("welcome");
  if (welcome) welcome.remove();

  const msg = document.createElement("div");
  msg.className = `msg ${role}`;
  msg.innerHTML = `
    <div class="avatar">${role === "user" ? "🧑" : "🤖"}</div>
    <div class="bubble">${renderMarkdown(text)}</div>
  `;
  messagesEl.appendChild(msg);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return msg;
}

function showTyping() {
  const msg = document.createElement("div");
  msg.className = "msg assistant";
  msg.id = "typingMsg";
  msg.innerHTML = `
    <div class="avatar">🤖</div>
    <div class="bubble"><div class="typing"><span></span><span></span><span></span></div></div>
  `;
  messagesEl.appendChild(msg);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function hideTyping() {
  const t = document.getElementById("typingMsg");
  if (t) t.remove();
}

/* ---------- Send message ---------- */
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text) return;

  addMessage("user", text);
  input.value = "";
  input.style.height = "auto";
  sendBtn.disabled = true;
  showTyping();

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: text,
        model: modelSelect.value || null,
        temperature: parseFloat(tempRange.value),
      }),
    });
    const data = await res.json();
    hideTyping();
    addMessage("assistant", data.reply || "Sorry, I got an empty reply.");
  } catch (err) {
    hideTyping();
    addMessage("assistant", "⚠️ Could not reach the server. Is `python app.py` running?");
  } finally {
    sendBtn.disabled = false;
    input.focus();
  }
});

/* ---------- Enter to send, Shift+Enter for new line ---------- */
input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    form.requestSubmit();
  }
});

// Auto-grow the textarea as you type
input.addEventListener("input", () => {
  input.style.height = "auto";
  input.style.height = Math.min(input.scrollHeight, 120) + "px";
});

/* ---------- Suggestion chips ---------- */
document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    input.value = chip.textContent;
    form.requestSubmit();
  });
});

/* ---------- New Chat button ---------- */
document.getElementById("newChatBtn").addEventListener("click", async () => {
  await fetch("/api/clear", { method: "POST" });
  messagesEl.innerHTML = `
    <div class="welcome" id="welcome">
      <div class="welcome-icon">👋</div>
      <h3>New chat started</h3>
      <p>Ask me anything — I run entirely on your computer.</p>
    </div>
  `;
});

/* ---------- Temperature slider ---------- */
tempRange.addEventListener("input", () => {
  tempValue.textContent = tempRange.value;
});

/* ---------- Load models + health status on page load ---------- */
async function loadModels() {
  try {
    const res = await fetch("/api/models");
    const data = await res.json();
    modelSelect.innerHTML = "";
    (data.models || []).forEach((name) => {
      const opt = document.createElement("option");
      opt.value = name;
      opt.textContent = name;
      modelSelect.appendChild(opt);
    });
  } catch {
    /* backend not up yet — keep default option */
  }
}

async function checkHealth() {
  try {
    const res = await fetch("/api/health");
    const data = await res.json();
    if (data.status === "ok") {
      statusDot.className = "dot online";
      statusText.textContent = `LLM online (${data.provider})`;
    } else {
      statusDot.className = "dot offline";
      statusText.textContent = "LLM offline — demo mode";
    }
  } catch {
    statusDot.className = "dot offline";
    statusText.textContent = "Server not reachable";
  }
}

loadModels();
checkHealth();
input.focus();
