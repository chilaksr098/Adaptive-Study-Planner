"""Tests for SM-2 algorithm."""

import pytest
from src.core.sm2 import (
    update_sm2,
    SM2State,
    get_initial_sm2_state,
    calculate_next_review_date,
)
from datetime import datetime, timedelta


def test_get_initial_sm2_state():
    """Test initial SM-2 state."""
    state = get_initial_sm2_state()
    assert state.ef == 2.5
    assert state.interval == 1
    assert state.repetitions == 0


def test_update_sm2_quality_low():
    """Test SM-2 update with low quality (reset)."""
    state = SM2State(ef=2.5, interval=10, repetitions=5)
    new_state = update_sm2(2, state)  # Quality < 3
    
    assert new_state.repetitions == 0
    assert new_state.interval == 1
    assert new_state.ef == 2.5  # EF doesn't change on reset


def test_update_sm2_quality_high():
    """Test SM-2 update with high quality."""
    state = SM2State(ef=2.5, interval=1, repetitions=0)
    new_state = update_sm2(5, state)  # Quality = 5
    
    assert new_state.repetitions == 1
    assert new_state.interval == 1  # First repetition
    assert new_state.ef > 2.5  # EF should increase


def test_update_sm2_second_repetition():
    """Test SM-2 update for second repetition."""
    state = SM2State(ef=2.5, interval=1, repetitions=1)
    new_state = update_sm2(4, state)
    
    assert new_state.repetitions == 2
    assert new_state.interval == 6  # Second repetition = 6 days


def test_update_sm2_ef_minimum():
    """Test that EF has minimum value of 1.3."""
    state = SM2State(ef=1.3, interval=1, repetitions=5)
    new_state = update_sm2(0, state)  # Very low quality
    
    # After reset, should still maintain minimum
    new_state = update_sm2(3, new_state)
    assert new_state.ef >= 1.3


def test_update_sm2_invalid_quality():
    """Test SM-2 update with invalid quality."""
    state = SM2State(ef=2.5, interval=1, repetitions=0)
    
    with pytest.raises(ValueError):
        update_sm2(6, state)  # Quality > 5
    
    with pytest.raises(ValueError):
        update_sm2(-1, state)  # Quality < 0


def test_calculate_next_review_date():
    """Test next review date calculation."""
    current_date = datetime(2024, 1, 1)
    interval = 7
    
    next_date = calculate_next_review_date(current_date, interval)
    expected_date = datetime(2024, 1, 8)
    
    assert next_date == expected_date


def test_sm2_interval_progression():
    """Test SM-2 interval progression over multiple reviews."""
    state = get_initial_sm2_state()
    
    # First review (quality 5)
    state = update_sm2(5, state)
    assert state.interval == 1
    assert state.repetitions == 1
    
    # Second review (quality 5)
    state = update_sm2(5, state)
    assert state.interval == 6
    assert state.repetitions == 2
    
    # Third review (quality 5)
    state = update_sm2(5, state)
    assert state.interval > 6  # Should increase
    assert state.repetitions == 3

