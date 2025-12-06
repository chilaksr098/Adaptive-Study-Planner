"""Hybrid scheduler combining SM-2 algorithm with ML predictions."""

from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import yaml
from pathlib import Path

from sqlalchemy.orm import Session

from src.db.models import Item, ItemState, User
from src.db.database import get_db_session
from src.core.sm2 import SM2State, get_initial_sm2_state
from src.core.features import extract_features, features_to_array
from src.core.recall_model import get_model
from src.utils.logger import logger


def load_config() -> dict:
    """Load configuration from config.yaml."""
    config_path = Path(__file__).parent.parent.parent / "configs" / "config.yaml"
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def calculate_ml_adjusted_interval(
    sm2_interval: int, p_recall: float, config: Optional[dict] = None
) -> int:
    """
    Calculate ML-adjusted interval based on predicted recall probability.
    
    Args:
        sm2_interval: SM-2 calculated interval in days
        p_recall: Predicted recall probability (0-1)
        config: Configuration dictionary
        
    Returns:
        Adjusted interval in days
    """
    if config is None:
        config = load_config()
    
    scheduler_config = config.get("scheduler", {})
    min_interval = scheduler_config.get("min_interval_days", 1)
    max_interval = scheduler_config.get("max_interval_days", 365)
    adjustment_factor = scheduler_config.get("ml_adjustment_factor", 0.3)
    
    # Adjust interval based on recall probability
    if p_recall < 0.5:
        # Low confidence, reduce interval
        adjusted = sm2_interval * (0.5 + p_recall)
    else:
        # High confidence, can extend slightly
        adjusted = sm2_interval * (1.0 + (p_recall - 0.5) * adjustment_factor)
    
    # Clamp to min/max
    adjusted = max(min_interval, min(max_interval, int(round(adjusted))))
    
    return adjusted


def calculate_priority(
    p_recall: float,
    due_date: Optional[datetime],
    current_time: datetime,
    config: Optional[dict] = None,
) -> float:
    """
    Calculate priority score for an item.
    
    Args:
        p_recall: Predicted recall probability (0-1)
        due_date: Due date for review
        current_time: Current timestamp
        config: Configuration dictionary
        
    Returns:
        Priority score (higher = more urgent)
    """
    if config is None:
        config = load_config()
    
    scheduler_config = config.get("scheduler", {})
    priority_overdue_boost = scheduler_config.get("priority_overdue_boost", 0.1)
    hard_deadline_days = scheduler_config.get("hard_deadline_days", 7)
    hard_deadline_multiplier = scheduler_config.get("hard_deadline_multiplier", 2.0)
    
    # Base priority: inverse of recall probability
    base_priority = 1.0 - p_recall
    
    # Overdue boost
    overdue_boost = 1.0
    if due_date:
        overdue_days = max(0, (current_time - due_date).days)
        overdue_boost = 1.0 + (overdue_days * priority_overdue_boost)
        
        # Hard deadline boost
        if overdue_days > hard_deadline_days:
            overdue_boost *= hard_deadline_multiplier
    
    priority = base_priority * overdue_boost
    
    return priority


def recommend_next_items(user_id: int, k: int = 20, db: Optional[Session] = None) -> List[Dict[str, Any]]:
    """
    Recommend next items to study for a user.
    
    Args:
        user_id: User ID
        k: Number of items to recommend
        db: Database session (optional)
        
    Returns:
        List of item dictionaries with priority and metadata
    """
    if db is None:
        db = get_db_session()
        close_db = True
    else:
        close_db = False
    
    try:
        config = load_config()
        current_time = datetime.utcnow()
        model = get_model()
        
        # Get all items for user
        items = db.query(Item).filter(Item.user_id == user_id).all()
        
        if not items:
            logger.warning(f"No items found for user {user_id}")
            return []
        
        item_priorities = []
        
        for item in items:
            # Get item state
            item_state = db.query(ItemState).filter(ItemState.item_id == item.id).first()
            
            # Extract features
            try:
                features_dict = extract_features(item.id, user_id, current_time)
                features_array = features_to_array(features_dict)
                
                # Predict recall probability
                p_recall = model.predict_recall(features_array)
                
            except Exception as e:
                logger.error(f"Error predicting recall for item {item.id}: {e}")
                p_recall = 0.5  # Default fallback
            
            # Get SM-2 state
            if item_state:
                sm2_state = SM2State(
                    ef=item_state.ef,
                    interval=item_state.interval,
                    repetitions=item_state.repetitions,
                )
                due_date = item_state.due
            else:
                sm2_state = get_initial_sm2_state()
                due_date = None
            
            # Calculate ML-adjusted interval
            adjusted_interval = calculate_ml_adjusted_interval(
                sm2_state.interval, p_recall, config
            )
            
            # Calculate priority
            priority = calculate_priority(p_recall, due_date, current_time, config)
            
            item_priorities.append({
                "item_id": item.id,
                "front": item.front,
                "back": item.back,
                "topic": item.topic,
                "priority": priority,
                "predicted_recall": p_recall,
                "sm2_interval": sm2_state.interval,
                "adjusted_interval": adjusted_interval,
                "due_date": due_date.isoformat() if due_date else None,
                "repetitions": sm2_state.repetitions,
                "ef": sm2_state.ef,
            })
        
        # Sort by priority (descending)
        item_priorities.sort(key=lambda x: x["priority"], reverse=True)
        
        # Return top k
        result = item_priorities[:k]
        
        logger.info(f"Recommended {len(result)} items for user {user_id}")
        return result
        
    finally:
        if close_db:
            db.close()


def explain_schedule(item_id: int, user_id: int) -> Dict[str, Any]:
    """
    Generate human-readable explanation for why an item is scheduled.
    
    Args:
        item_id: Item ID
        user_id: User ID
        
    Returns:
        Dictionary with explanation details
    """
    db = get_db_session()
    try:
        config = load_config()
        current_time = datetime.utcnow()
        model = get_model()
        
        # Get item
        item = db.query(Item).filter(Item.id == item_id).first()
        if not item:
            raise ValueError(f"Item {item_id} not found")
        
        # Get item state
        item_state = db.query(ItemState).filter(ItemState.item_id == item_id).first()
        
        # Extract features and predict
        features_dict = extract_features(item_id, user_id, current_time)
        features_array = features_to_array(features_dict)
        p_recall = model.predict_recall(features_array)
        
        # Get SM-2 state
        if item_state:
            sm2_state = SM2State(
                ef=item_state.ef,
                interval=item_state.interval,
                repetitions=item_state.repetitions,
            )
            due_date = item_state.due
        else:
            sm2_state = get_initial_sm2_state()
            due_date = None
        
        # Calculate adjusted interval
        adjusted_interval = calculate_ml_adjusted_interval(
            sm2_state.interval, p_recall, config
        )
        
        # Calculate priority
        priority = calculate_priority(p_recall, due_date, current_time, config)
        
        # Generate explanation
        reasons = []
        
        if p_recall < 0.3:
            reasons.append("Low predicted recall probability")
        elif p_recall > 0.7:
            reasons.append("High predicted recall probability")
        
        if due_date and due_date < current_time:
            overdue_days = (current_time - due_date).days
            reasons.append(f"Overdue by {overdue_days} days")
        
        if item.difficulty > 0.7:
            reasons.append("High difficulty item")
        
        if sm2_state.repetitions == 0:
            reasons.append("New item (never reviewed)")
        
        if not reasons:
            reasons.append("Normal scheduling")
        
        explanation_text = (
            f"Item has predicted recall probability of {p_recall:.1%}. "
            f"SM-2 algorithm suggests an interval of {sm2_state.interval} days, "
            f"which has been adjusted to {adjusted_interval} days based on ML predictions. "
            f"Priority score: {priority:.2f}. "
            + " ".join(reasons) + "."
        )
        
        return {
            "item_id": item_id,
            "explanation": {
                "ml_probability": p_recall,
                "sm2_interval": sm2_state.interval,
                "adjusted_interval": adjusted_interval,
                "priority_score": priority,
                "reason": explanation_text,
                "ef": sm2_state.ef,
                "repetitions": sm2_state.repetitions,
                "due_date": due_date.isoformat() if due_date else None,
            },
        }
        
    finally:
        db.close()

