#!/bin/bash
# Run the chatbot on Mac / Linux
echo "Starting AI Chatbot (Local)..."

if [ ! -d "venv" ]; then
  echo "[INFO] Creating virtual environment and installing packages..."
  python3 -m venv venv
  source venv/bin/activate
  pip install -r requirements.txt
else
  source venv/bin/activate
fi

[ ! -f ".env" ] && cp .env.example .env

python app.py
