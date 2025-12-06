"""Tests for scheduler module."""

import pytest
from datetime import datetime, timedelta
from src.core.scheduler import (
    calculate_ml_adjusted_interval,
    calculate_priority,
    recommend_next_items,
    explain_schedule,
)
from src.core.sm2 import SM2State


def test_calculate_ml_adjusted_interval():
    """Test ML-adjusted interval calculation."""
    # Low recall probability should reduce interval
    interval = calculate_ml_adjusted_interval(10, 0.3)
    assert interval < 10
    assert interval >= 1
    
    # High recall probability can extend interval
    interval = calculate_ml_adjusted_interval(10, 0.8)
    assert interval >= 10
    
    # Minimum interval enforced
    interval = calculate_ml_adjusted_interval(1, 0.1)
    assert interval >= 1


def test_calculate_priority():
    """Test priority calculation."""
    current_time = datetime.utcnow()
    
    # Low recall = high priority
    priority = calculate_priority(0.2, None, current_time)
    assert priority > 0.5
    
    # High recall = low priority
    priority = calculate_priority(0.8, None, current_time)
    assert priority < 0.5
    
    # Overdue items get boost
    due_date = current_time - timedelta(days=5)
    priority_overdue = calculate_priority(0.5, due_date, current_time)
    priority_not_due = calculate_priority(0.5, None, current_time)
    assert priority_overdue > priority_not_due


def test_recommend_next_items_empty():
    """Test recommendation with no items."""
    # This would require database setup, so we'll test the logic
    # In a real test, we'd use fixtures to set up test data
    pass


def test_explain_schedule():
    """Test schedule explanation generation."""
    # This would require database setup
    # In a real test, we'd use fixtures
    pass

