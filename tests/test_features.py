"""Tests for feature engineering module."""

import pytest
import numpy as np
from datetime import datetime
from src.core.features import extract_features, features_to_array


def test_features_to_array():
    """Test feature dictionary to array conversion."""
    features = {
        "time_since_last_review": 5.0,
        "previous_interval": 10.0,
        "repetitions_count": 3.0,
        "last_quality": 0.8,
        "rolling_accuracy": 0.7,
        "response_time": 0.5,
        "item_difficulty": 0.6,
        "user_accuracy": 0.75,
        "hour_of_day": 0.5,
        "day_of_week": 0.3,
    }
    
    array = features_to_array(features)
    assert array.shape == (1, 10)
    assert isinstance(array, np.ndarray)


def test_features_to_array_custom_order():
    """Test feature array with custom order."""
    features = {
        "time_since_last_review": 5.0,
        "previous_interval": 10.0,
        "repetitions_count": 3.0,
        "last_quality": 0.8,
        "rolling_accuracy": 0.7,
        "response_time": 0.5,
        "item_difficulty": 0.6,
        "user_accuracy": 0.75,
        "hour_of_day": 0.5,
        "day_of_week": 0.3,
    }
    
    custom_order = ["time_since_last_review", "previous_interval"]
    array = features_to_array(features, feature_order=custom_order)
    assert array.shape == (1, 2)
    assert array[0, 0] == 5.0
    assert array[0, 1] == 10.0


def test_extract_features_requires_db():
    """Test that extract_features requires database."""
    # This test would require database setup with fixtures
    # In a real test environment, we'd set up test database
    pass

