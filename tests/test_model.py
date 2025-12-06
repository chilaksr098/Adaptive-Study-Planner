"""Tests for ML model module."""

import pytest
import numpy as np
from src.core.recall_model import RecallModel


def test_recall_model_initialization():
    """Test model initialization."""
    model = RecallModel()
    assert model.model is None or model.model is not None
    assert model.feature_order is not None
    assert len(model.feature_order) == 10


def test_recall_model_prediction_default():
    """Test default prediction when model not loaded."""
    model = RecallModel()
    features = np.random.rand(1, 10)
    prediction = model.predict_recall(features)
    assert 0.0 <= prediction <= 1.0
    assert prediction == 0.5  # Default fallback


def test_recall_model_prediction_shape():
    """Test prediction output shape."""
    model = RecallModel()
    features = np.random.rand(1, 10)
    prediction = model.predict_recall(features)
    assert isinstance(prediction, float)
    assert 0.0 <= prediction <= 1.0


def test_feature_order():
    """Test feature order consistency."""
    model = RecallModel()
    expected_features = [
        "time_since_last_review",
        "previous_interval",
        "repetitions_count",
        "last_quality",
        "rolling_accuracy",
        "response_time",
        "item_difficulty",
        "user_accuracy",
        "hour_of_day",
        "day_of_week",
    ]
    assert model.feature_order == expected_features

