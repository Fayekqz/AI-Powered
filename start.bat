@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

call .venv\Scripts\activate.bat

echo Installing/verifying dependencies...
pip install -r requirements.txt

if not exist ".env" if exist ".env.example" (
    copy .env.example .env >nul
)

echo Starting Student Success Intelligence System...
streamlit run app.py
endlocal
