@echo off
REM Double-click this file to run the chatbot on Windows
echo Starting AI Chatbot (Local)...

REM Activate virtual environment if it exists
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo [INFO] venv not found. Creating it and installing packages...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
)

REM Create .env from example if missing
if not exist .env (
    copy .env.example .env >nul
)

python app.py
pause
