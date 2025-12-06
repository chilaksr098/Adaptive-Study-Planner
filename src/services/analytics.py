"""Analytics and statistics computation services."""

from datetime import datetime, timedelta, date
from typing import Dict, List, Any, Optional
import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import func

from src.db.models import User, Item, ItemState, StudyLog, UserStats
from src.db.database import get_db_session
from src.utils.logger import logger


def compute_retention_curve(user_id: int, db: Optional[Session] = None) -> Dict[str, Any]:
    """
    Compute retention curve showing recall rate over time.
    
    Args:
        user_id: User ID
        db: Database session (optional)
        
    Returns:
        Dictionary with retention curve data
    """
    if db is None:
        db = get_db_session()
        close_db = True
    else:
        close_db = False
    
    try:
        # Get all study logs for user
        logs = (
            db.query(StudyLog)
            .filter(StudyLog.user_id == user_id)
            .order_by(StudyLog.timestamp.asc())
            .all()
        )
        
        if not logs:
            return {"days": [], "retention_rate": []}
        
        # Group by days since first review
        first_review = logs[0].timestamp
        retention_data = {}
        
        for log in logs:
            days_since_start = (log.timestamp - first_review).days
            if days_since_start not in retention_data:
                retention_data[days_since_start] = {"total": 0, "recalled": 0}
            
            retention_data[days_since_start]["total"] += 1
            if log.quality >= 3:  # Consider quality >= 3 as recalled
                retention_data[days_since_start]["recalled"] += 1
        
        # Calculate retention rates
        days = sorted(retention_data.keys())
        retention_rates = [
            retention_data[d]["recalled"] / retention_data[d]["total"]
            for d in days
        ]
        
        return {"days": days, "retention_rate": retention_rates}
        
    finally:
        if close_db:
            db.close()


def compute_accuracy_trend(user_id: int, db: Optional[Session] = None) -> Dict[str, Any]:
    """
    Compute accuracy trend over time.
    
    Args:
        user_id: User ID
        db: Database session (optional)
        
    Returns:
        Dictionary with accuracy trend data
    """
    if db is None:
        db = get_db_session()
        close_db = True
    else:
        close_db = False
    
    try:
        # Get study logs grouped by date
        logs = (
            db.query(
                func.date(StudyLog.timestamp).label("date"),
                func.avg(StudyLog.quality).label("avg_quality"),
                func.count(StudyLog.id).label("count"),
            )
            .filter(StudyLog.user_id == user_id)
            .group_by(func.date(StudyLog.timestamp))
            .order_by(func.date(StudyLog.timestamp).asc())
            .all()
        )
        
        # Handle both date objects and strings
        dates = []
        for log in logs:
            if isinstance(log.date, str):
                dates.append(log.date)
            else:
                dates.append(log.date.isoformat())
        accuracies = [log.avg_quality / 5.0 for log in logs]  # Normalize to 0-1
        counts = [log.count for log in logs]
        
        return {
            "dates": dates,
            "accuracies": accuracies,
            "review_counts": counts,
        }
        
    finally:
        if close_db:
            db.close()


def compute_difficulty_heatmap(user_id: int, db: Optional[Session] = None) -> Dict[str, Any]:
    """
    Compute difficulty vs accuracy heatmap.
    
    Args:
        user_id: User ID
        db: Database session (optional)
        
    Returns:
        Dictionary with heatmap data
    """
    if db is None:
        db = get_db_session()
        close_db = True
    else:
        close_db = False
    
    try:
        # Get items with their difficulty and average quality
        results = (
            db.query(
                Item.difficulty,
                func.avg(StudyLog.quality).label("avg_quality"),
                func.count(StudyLog.id).label("review_count"),
            )
            .join(StudyLog, Item.id == StudyLog.item_id)
            .filter(Item.user_id == user_id)
            .group_by(Item.difficulty)
            .all()
        )
        
        difficulties = [r.difficulty for r in results]
        accuracies = [r.avg_quality / 5.0 for r in results]  # Normalize
        counts = [r.review_count for r in results]
        
        return {
            "difficulties": difficulties,
            "accuracies": accuracies,
            "review_counts": counts,
        }
        
    finally:
        if close_db:
            db.close()


def compute_ef_progression(user_id: int, db: Optional[Session] = None) -> Dict[str, Any]:
    """
    Compute ease factor (EF) progression over time.
    
    Args:
        user_id: User ID
        db: Database session (optional)
        
    Returns:
        Dictionary with EF progression data
    """
    if db is None:
        db = get_db_session()
        close_db = True
    else:
        close_db = False
    
    try:
        # Get item states with their items
        item_states = (
            db.query(ItemState, Item)
            .join(Item, ItemState.item_id == Item.id)
            .filter(Item.user_id == user_id)
            .all()
        )
        
        efs = [state.ItemState.ef for state in item_states]
        repetitions = [state.ItemState.repetitions for state in item_states]
        
        return {
            "efs": efs,
            "repetitions": repetitions,
        }
        
    finally:
        if close_db:
            db.close()


def compute_daily_reviews(user_id: int, days: int = 30, db: Optional[Session] = None) -> Dict[str, Any]:
    """
    Compute daily review counts.
    
    Args:
        user_id: User ID
        days: Number of days to look back
        db: Database session (optional)
        
    Returns:
        Dictionary with daily review data
    """
    if db is None:
        db = get_db_session()
        close_db = True
    else:
        close_db = False
    
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        logs = (
            db.query(
                func.date(StudyLog.timestamp).label("date"),
                func.count(StudyLog.id).label("count"),
            )
            .filter(StudyLog.user_id == user_id)
            .filter(StudyLog.timestamp >= cutoff_date)
            .group_by(func.date(StudyLog.timestamp))
            .order_by(func.date(StudyLog.timestamp).asc())
            .all()
        )
        
        # Create full date range
        date_dict = {}
        for log in logs:
            # Handle both date objects and strings
            if isinstance(log.date, str):
                date_str = log.date
            else:
                date_str = log.date.isoformat()
            date_dict[date_str] = log.count
        
        dates = []
        counts = []
        for i in range(days):
            d = (datetime.utcnow() - timedelta(days=days - i - 1)).date()
            date_str = d.isoformat()
            dates.append(date_str)
            counts.append(date_dict.get(date_str, 0))
        
        return {"dates": dates, "counts": counts}
        
    finally:
        if close_db:
            db.close()


def compute_time_spent(user_id: int, db: Optional[Session] = None) -> float:
    """
    Compute total time spent studying in minutes.
    
    Args:
        user_id: User ID
        db: Database session (optional)
        
    Returns:
        Total time in minutes
    """
    if db is None:
        db = get_db_session()
        close_db = True
    else:
        close_db = False
    
    try:
        result = (
            db.query(func.sum(StudyLog.response_time))
            .filter(StudyLog.user_id == user_id)
            .filter(StudyLog.response_time.isnot(None))
            .scalar()
        )
        
        if result is None:
            return 0.0
        
        return float(result / 60.0)  # Convert seconds to minutes
        
    finally:
        if close_db:
            db.close()

