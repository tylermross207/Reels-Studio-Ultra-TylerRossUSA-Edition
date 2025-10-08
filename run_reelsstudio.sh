#!/bin/bash
# Reels Studio Ultra Launcher for macOS/Linux

echo "🚀 Launching Reels Studio Ultra — TylerRossUSA Edition"

# Check if venv exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate venv
source .venv/bin/activate

# Install/update requirements
echo "Installing dependencies..."
pip install -r requirements.txt

# Run app
echo "Starting Streamlit app..."
streamlit run app.py
