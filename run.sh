#!/bin/bash
# Run SkyLink project (server + GUI)

echo "🚀 Starting SkyLink..."

# --- API Keys ---
export AMADEUS_CLIENT_ID=LNNBAcaGspKmUu8HTVvEe2SUCfJHTSbo
export AMADEUS_CLIENT_SECRET=OdFifG4YfFYqZkXX
export OPENWEATHER_API_KEY=205b81e0feb6bbfe69f1db0d096b401e

# Start server
cd server
uvicorn app.main:app --reload --port 8000 &
SERVER_PID=$!
cd ..

# Start GUI
export PYTHONPATH=$(pwd)
python3 gui/main.py &
GUI_PID=$!

# Wait for processes
wait $SERVER_PID $GUI_PID
