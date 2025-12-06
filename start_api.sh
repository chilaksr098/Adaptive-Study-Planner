#!/bin/bash

# Start FastAPI server

echo "Starting FastAPI server..."
echo "API will be available at http://localhost:8000"
echo "API docs at http://localhost:8000/docs"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Start server
uvicorn src.api.app:app --reload --host 0.0.0.0 --port 8000

