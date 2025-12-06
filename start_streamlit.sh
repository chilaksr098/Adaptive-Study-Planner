#!/bin/bash

# Start Streamlit frontend

echo "Starting Streamlit frontend..."
echo "Web interface will be available at http://localhost:8501"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Start Streamlit
streamlit run src/web/streamlit_app.py

