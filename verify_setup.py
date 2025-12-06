#!/usr/bin/env python3
"""Verification script to test that all components are working."""

import sys
from pathlib import Path

def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")
    try:
        import sqlalchemy
        import fastapi
        import streamlit
        import pandas
        import numpy
        import xgboost
        import sklearn
        import joblib
        import yaml
        print("  ✓ All dependencies imported successfully")
        return True
    except ImportError as e:
        print(f"  ✗ Import error: {e}")
        print("  Please install dependencies: pip install -r requirements.txt")
        return False

def test_database():
    """Test database initialization."""
    print("\nTesting database...")
    try:
        from src.db.database import init_db
        init_db()
        print("  ✓ Database initialized successfully")
        return True
    except Exception as e:
        print(f"  ✗ Database error: {e}")
        return False

def test_sm2():
    """Test SM-2 algorithm."""
    print("\nTesting SM-2 algorithm...")
    try:
        from src.core.sm2 import update_sm2, get_initial_sm2_state
        state = get_initial_sm2_state()
        new_state = update_sm2(5, state)
        assert new_state.repetitions == 1
        assert new_state.ef > 2.5
        print(f"  ✓ SM-2 algorithm working (EF={new_state.ef:.2f}, Interval={new_state.interval})")
        return True
    except Exception as e:
        print(f"  ✗ SM-2 error: {e}")
        return False

def test_ml_model():
    """Test ML model loading."""
    print("\nTesting ML model...")
    try:
        from src.core.recall_model import RecallModel
        import numpy as np
        model = RecallModel()
        features = np.random.rand(1, 10)
        pred = model.predict_recall(features)
        assert 0.0 <= pred <= 1.0
        print(f"  ✓ ML model working (prediction={pred:.3f})")
        return True
    except Exception as e:
        print(f"  ✗ ML model error: {e}")
        return False

def test_scheduler():
    """Test scheduler."""
    print("\nTesting scheduler...")
    try:
        from src.core.scheduler import calculate_ml_adjusted_interval, calculate_priority
        from datetime import datetime
        interval = calculate_ml_adjusted_interval(10, 0.5)
        assert interval >= 1
        priority = calculate_priority(0.5, None, datetime.utcnow())
        assert priority >= 0
        print(f"  ✓ Scheduler working (interval={interval}, priority={priority:.2f})")
        return True
    except Exception as e:
        print(f"  ✗ Scheduler error: {e}")
        return False

def test_api():
    """Test API imports."""
    print("\nTesting API...")
    try:
        from src.api.app import app
        assert app is not None
        print("  ✓ FastAPI app created successfully")
        return True
    except Exception as e:
        print(f"  ✗ API error: {e}")
        return False

def test_demo_user():
    """Test demo user creation."""
    print("\nTesting demo user creation...")
    try:
        from src.data.synthetic_generator import create_demo_user
        result = create_demo_user()
        assert "user_id" in result
        assert "items_created" in result
        print(f"  ✓ Demo user created (User ID={result['user_id']}, Items={result['items_created']})")
        return True
    except Exception as e:
        print(f"  ✗ Demo user error: {e}")
        return False

def main():
    """Run all verification tests."""
    print("=" * 50)
    print("Adaptive Study Planner - Setup Verification")
    print("=" * 50)
    print()
    
    results = []
    results.append(("Imports", test_imports()))
    results.append(("Database", test_database()))
    results.append(("SM-2 Algorithm", test_sm2()))
    results.append(("ML Model", test_ml_model()))
    results.append(("Scheduler", test_scheduler()))
    results.append(("API", test_api()))
    results.append(("Demo User", test_demo_user()))
    
    print("\n" + "=" * 50)
    print("Verification Summary")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status}: {name}")
    
    print()
    print(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✅ All tests passed! The system is ready to use.")
        print("\nNext steps:")
        print("  1. Start API: uvicorn src.api.app:app --reload")
        print("  2. Start Streamlit: streamlit run src/web/streamlit_app.py")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        print("   Make sure dependencies are installed: pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(main())

