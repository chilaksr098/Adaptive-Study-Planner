"""Feature engineering for ML model."""

from datetime import datetime, timedelta
from typing import Dict, List, Optional
import numpy as np
import yaml
import os
from pathlib import Path

from src.db.models import Item, ItemState, StudyLog, User, UserStats
from src.db.database import get_db_session
from src.utils.logger import logger


def load_config() -> dict:
    """Load configuration from config.yaml."""
    config_path = Path(__file__).parent.parent.parent / "configs" / "config.yaml"
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def extract_features(item_id: int, user_id: int, current_time: Optional[datetime] = None) -> Dict[str, float]:
    """
    Extract all features for ML model prediction.
    
    Args:
        item_id: Item ID
        user_id: User ID
        current_time: Current timestamp (defaults to now)
        
    Returns:
        Dictionary of feature names to values
    """
    if current_time is None:
        current_time = datetime.utcnow()
    
    config = load_config()
    feature_config = config.get("features", {})
    rolling_window = feature_config.get("rolling_window", 10)
    response_time_max = feature_config.get("response_time_max", 60.0)
    default_quality = feature_config.get("default_quality", 3)
    
    db = get_db_session()
    try:
        # Get item and state
        item = db.query(Item).filter(Item.id == item_id).first()
        if not item:
            raise ValueError(f"Item {item_id} not found")
        
        item_state = db.query(ItemState).filter(ItemState.item_id == item_id).first()
        
        # Get study logs for this item
        study_logs = (
            db.query(StudyLog)
            .filter(StudyLog.item_id == item_id)
            .order_by(StudyLog.timestamp.desc())
            .all()
        )
        
        # Get user stats
        user_stats = db.query(UserStats).filter(UserStats.user_id == user_id).first()
        
        # Get all user study logs for rolling accuracy
        all_user_logs = (
            db.query(StudyLog)
            .filter(StudyLog.user_id == user_id)
            .order_by(StudyLog.timestamp.desc())
            .limit(rolling_window)
            .all()
        )
        
        # Feature 1: time_since_last_review
        if item_state and item_state.last_seen:
            time_since_last_review = (current_time - item_state.last_seen).total_seconds() / 86400.0  # Days
        else:
            time_since_last_review = 0.0
        
        # Feature 2: previous_interval
        if item_state:
            previous_interval = float(item_state.interval)
        else:
            previous_interval = 1.0
        
        # Feature 3: repetitions_count
        if item_state:
            repetitions_count = float(item_state.repetitions)
        else:
            repetitions_count = 0.0
        
        # Feature 4: last_quality
        if study_logs:
            last_quality = float(study_logs[0].quality)
        else:
            last_quality = float(default_quality)
        
        # Feature 5: rolling_accuracy
        if all_user_logs:
            recent_qualities = [log.quality for log in all_user_logs]
            rolling_accuracy = np.mean(recent_qualities) / 5.0  # Normalize to 0-1
        else:
            rolling_accuracy = 0.5  # Default neutral
        
        # Feature 6: response_time
        if study_logs and study_logs[0].response_time is not None:
            response_time = min(study_logs[0].response_time / response_time_max, 1.0)  # Normalize
        else:
            response_time = 0.5  # Default neutral
        
        # Feature 7: item_difficulty
        item_difficulty = float(item.difficulty)
        
        # Feature 8: user_accuracy
        if user_stats and user_stats.reviews_completed > 0:
            user_accuracy = user_stats.avg_accuracy
        else:
            user_accuracy = 0.5  # Default neutral
        
        # Feature 9: hour_of_day
        hour_of_day = current_time.hour / 23.0  # Normalize to 0-1
        
        # Feature 10: day_of_week
        day_of_week = current_time.weekday() / 6.0  # Normalize to 0-1
        
        features = {
            "time_since_last_review": time_since_last_review,
            "previous_interval": previous_interval,
            "repetitions_count": repetitions_count,
            "last_quality": last_quality / 5.0,  # Normalize to 0-1
            "rolling_accuracy": rolling_accuracy,
            "response_time": response_time,
            "item_difficulty": item_difficulty,
            "user_accuracy": user_accuracy,
            "hour_of_day": hour_of_day,
            "day_of_week": day_of_week,
        }
        
        logger.debug(f"Extracted features for item {item_id}: {features}")
        return features
        
    finally:
        db.close()


def features_to_array(features: Dict[str, float], feature_order: Optional[List[str]] = None) -> np.ndarray:
    """
    Convert features dictionary to numpy array.
    
    Args:
        features: Dictionary of feature names to values
        feature_order: Order of features (if None, uses default order)
        
    Returns:
        Numpy array of feature values
    """
    if feature_order is None:
        feature_order = [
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
    
    return np.array([features[f] for f in feature_order]).reshape(1, -1)

