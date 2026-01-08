#!/bin/bash
set -e

# Cleanup on exit
trap "kill 0" EXIT

echo "Starting Paper Agent Backend..."
source .venv/bin/activate
# Run from root so 'backend' package is recognized
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 &


echo "Starting Paper Agent Frontend..."
cd frontend
npm run dev -- --host &
cd ..

echo "Paper Agent is running!"
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:5173"

wait
