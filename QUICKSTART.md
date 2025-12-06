# 🚀 Quick Start Guide

Get the Adaptive Study Planner up and running in minutes!

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)

## Step 1: Install Dependencies

### Option A: Using the Setup Script (Recommended)

```bash
chmod +x setup.sh
./setup.sh
```

### Option B: Manual Installation

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Verify Setup

Run the verification script to ensure everything is working:

```bash
python3 verify_setup.py
```

You should see all tests passing (✓).

## Step 3: Initialize Database

The database will be automatically created on first run, but you can also initialize it manually:

```bash
python3 -c "from src.db.database import init_db; init_db()"
```

## Step 4: Start the API Server

In one terminal:

```bash
# Activate virtual environment (if not already active)
source venv/bin/activate

# Start FastAPI server
uvicorn src.api.app:app --reload
```

The API will be available at `http://localhost:8000`

- API Documentation: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

## Step 5: Start the Streamlit Frontend

In a **new terminal**:

```bash
# Activate virtual environment
source venv/bin/activate

# Start Streamlit
streamlit run src/web/streamlit_app.py
```

The web interface will open automatically at `http://localhost:8501`

## Step 6: Use the Application

1. **Open the Streamlit app** in your browser (usually opens automatically)
2. **Click "Initialize Demo Account"** on the Home page
3. **Create your own flashcards** (optional):
   - Go to "Create Flashcards" page
   - Choose Q&A Format or AI Generation
   - Paste your study material
   - Generate flashcards automatically!
4. **Start studying!** Go to the Study Session page and review flashcards
5. **Track progress** on the Dashboard page

## Optional: Train the ML Model

If you want to train your own model:

```bash
# Generate synthetic training data
python3 -c "from src.data.synthetic_generator import generate_synthetic_data, save_synthetic_data; from pathlib import Path; df = generate_synthetic_data(); save_synthetic_data(df, 'data/synthetic/training_data.csv')"

# Open training notebook
jupyter notebook notebooks/training.ipynb
```

## Troubleshooting

### Import Errors

If you see `ModuleNotFoundError`, make sure:
1. Virtual environment is activated
2. Dependencies are installed: `pip install -r requirements.txt`

### Database Errors

If you see database errors:
1. Make sure the `data/` directory exists
2. Run: `python3 -c "from src.db.database import init_db; init_db()"`

### Port Already in Use

If port 8000 or 8501 is already in use:
- Change API port: `uvicorn src.api.app:app --port 8001`
- Change Streamlit port: `streamlit run src/web/streamlit_app.py --server.port 8502`

## Next Steps

- Read the [README.md](README.md) for detailed documentation
- Check [ARCHITECTURE.md](ARCHITECTURE.md) for system design
- Explore the API at `http://localhost:8000/docs`
- Run tests: `pytest tests/`

## Getting Help

- Check the [README.md](README.md) for detailed information
- Review the API documentation at `/docs` endpoint
- Check logs in `logs/app.log`

---

**Happy Learning! 🎓**

