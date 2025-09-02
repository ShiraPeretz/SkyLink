#!/bin/bash
# Run SkyLink project (server + GUI)

echo "🚀 Starting SkyLink..."

# Start server
cd server
uvicorn app.main:app --reload --port 8000 &
SERVER_PID=$!
cd ..

# Start GUI
export PYTHONPATH=$(pwd)   # 👈 מוסיף את SkyLink לשורש של החבילה
python3 gui/main.py &
GUI_PID=$!

# Wait for processes
wait $SERVER_PID $GUI_PID

export AMADEUS_CLIENT_ID=LNNBAcaGspKmUu8HTVvEe2SUCfJHTSbo
export AMADEUS_CLIENT_SECRET=OdFifG4YfFYqZkXX
