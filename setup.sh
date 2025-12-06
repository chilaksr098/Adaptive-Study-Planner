#!/bin/bash

# Adaptive Study Planner - Setup Script

echo "🎓 Adaptive Study Planner - Setup"
echo "=================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Initialize database
echo ""
echo "Initializing database..."
python3 -c "from src.db.database import init_db; init_db(); print('✓ Database initialized')"

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Start API: uvicorn src.api.app:app --reload"
echo "3. Start Streamlit (in new terminal): streamlit run src/web/streamlit_app.py"
echo ""

