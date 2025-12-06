"""Study session management service."""

from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session

from src.db.models import Item, ItemState, StudyLog, UserStats, User
from src.db.database import get_db_session
from src.core.sm2 import update_sm2, SM2State, get_initial_sm2_state, calculate_next_review_date
from src.core.features import extract_features, features_to_array
from src.core.recall_model import get_model
from src.utils.logger import logger


def submit_answer(
    user_id: int,
    item_id: int,
    quality: int,
    response_time: Optional[float] = None,
    db: Optional[Session] = None,
) -> Dict[str, Any]:
    """
    Submit an answer for a study item and update all relevant state.
    
    Args:
        user_id: User ID
        item_id: Item ID
        quality: Quality rating (0-5)
        response_time: Response time in seconds (optional)
        db: Database session (optional)
        
    Returns:
        Dictionary with updated state and statistics
        
    Raises:
        ValueError: If quality is not in range [0, 5] or item/user not found
    """
    if not 0 <= quality <= 5:
        raise ValueError(f"Quality must be between 0 and 5, got {quality}")
    
    if db is None:
        db = get_db_session()
        close_db = True
    else:
        close_db = False
    
    try:
        # Get item and verify user ownership
        item = db.query(Item).filter(Item.id == item_id, Item.user_id == user_id).first()
        if not item:
            raise ValueError(f"Item {item_id} not found for user {user_id}")
        
        current_time = datetime.utcnow()
        
        # Get or create item state
        item_state = db.query(ItemState).filter(ItemState.item_id == item_id).first()
        if not item_state:
            item_state = ItemState(
                item_id=item_id,
                ef=2.5,
                interval=1,
                repetitions=0,
            )
            db.add(item_state)
            db.flush()
        
        # Get current SM-2 state
        sm2_state = SM2State(
            ef=item_state.ef,
            interval=item_state.interval,
            repetitions=item_state.repetitions,
        )
        
        # Predict recall before update (for logging)
        try:
            features_dict = extract_features(item_id, user_id, current_time)
            features_array = features_to_array(features_dict)
            model = get_model()
            predicted_recall = model.predict_recall(features_array)
        except Exception as e:
            logger.warning(f"Error predicting recall: {e}")
            predicted_recall = None
        
        # Update SM-2 state
        updated_sm2 = update_sm2(quality, sm2_state)
        
        # Calculate next review date
        next_review = calculate_next_review_date(current_time, updated_sm2.interval)
        
        # Update item state
        item_state.ef = updated_sm2.ef
        item_state.interval = updated_sm2.interval
        item_state.repetitions = updated_sm2.repetitions
        item_state.last_seen = current_time
        item_state.due = next_review
        
        # Create study log
        study_log = StudyLog(
            item_id=item_id,
            user_id=user_id,
            timestamp=current_time,
            quality=quality,
            response_time=response_time,
            predicted_recall=predicted_recall,
        )
        db.add(study_log)
        
        # Update user stats
        user_stats = db.query(UserStats).filter(UserStats.user_id == user_id).first()
        if not user_stats:
            user_stats = UserStats(
                user_id=user_id,
                streak=0,
                avg_accuracy=0.0,
                reviews_completed=0,
            )
            db.add(user_stats)
            db.flush()
        
        # Update statistics
        user_stats.reviews_completed += 1
        
        # Calculate average accuracy (quality normalized to 0-1)
        all_logs = (
            db.query(StudyLog)
            .filter(StudyLog.user_id == user_id)
            .all()
        )
        if all_logs:
            total_quality = sum(log.quality for log in all_logs)
            user_stats.avg_accuracy = total_quality / (len(all_logs) * 5.0)
        
        # Update streak (simplified: increment if quality >= 3)
        today = current_time.date()
        if user_stats.last_study_date:
            yesterday = today - timedelta(days=1)
            if user_stats.last_study_date == yesterday or user_stats.last_study_date == today:
                if quality >= 3:
                    user_stats.streak += 1
                else:
                    user_stats.streak = 0
            else:
                user_stats.streak = 1 if quality >= 3 else 0
        else:
            user_stats.streak = 1 if quality >= 3 else 0
        
        user_stats.last_study_date = today
        
        db.commit()
        
        logger.info(
            f"Submitted answer: user={user_id}, item={item_id}, quality={quality}, "
            f"new_interval={updated_sm2.interval}, new_ef={updated_sm2.ef:.2f}"
        )
        
        return {
            "item_id": item_id,
            "updated_state": {
                "ef": updated_sm2.ef,
                "interval": updated_sm2.interval,
                "repetitions": updated_sm2.repetitions,
                "next_review": next_review.isoformat(),
            },
            "user_stats": {
                "streak": user_stats.streak,
                "avg_accuracy": user_stats.avg_accuracy,
                "reviews_completed": user_stats.reviews_completed,
            },
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error submitting answer: {e}")
        raise
    finally:
        if close_db:
            db.close()

