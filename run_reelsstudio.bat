@echo off
REM Reels Studio Ultra Launcher for Windows

echo 🚀 Launching Reels Studio Ultra — TylerRossUSA Edition

REM Check if venv exists
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

REM Activate venv
call .venv\Scripts\activate

REM Install/update requirements
echo Installing dependencies...
pip install -r requirements.txt

REM Run app
echo Starting Streamlit app...
streamlit run app.py
