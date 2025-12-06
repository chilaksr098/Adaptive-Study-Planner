"""SM-2 spaced repetition algorithm implementation."""

from datetime import datetime, timedelta
from typing import Dict, Any
from dataclasses import dataclass

from src.utils.logger import logger


@dataclass
class SM2State:
    """State container for SM-2 algorithm."""
    ef: float = 2.5  # Ease factor
    interval: int = 1  # Days
    repetitions: int = 0  # Number of successful reviews


def update_sm2(quality: int, current_state: SM2State) -> SM2State:
    """
    Update SM-2 state based on review quality.
    
    Args:
        quality: Quality rating (0-5)
        current_state: Current SM-2 state
        
    Returns:
        Updated SM-2 state
        
    Raises:
        ValueError: If quality is not in range [0, 5]
    """
    if not 0 <= quality <= 5:
        raise ValueError(f"Quality must be between 0 and 5, got {quality}")
    
    new_state = SM2State(
        ef=current_state.ef,
        interval=current_state.interval,
        repetitions=current_state.repetitions,
    )
    
    # If quality is less than 3, reset
    if quality < 3:
        new_state.repetitions = 0
        new_state.interval = 1
        logger.debug(f"Quality {quality} < 3, resetting SM-2 state")
    else:
        # Update ease factor
        new_state.repetitions = current_state.repetitions + 1
        ef_change = 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)
        new_state.ef = current_state.ef + ef_change
        
        # Ensure minimum EF of 1.3
        new_state.ef = max(1.3, new_state.ef)
        
        # Calculate new interval
        if new_state.repetitions == 1:
            new_state.interval = 1
        elif new_state.repetitions == 2:
            new_state.interval = 6
        else:
            new_state.interval = int(round(new_state.interval * new_state.ef))
        
        # Ensure minimum interval of 1 day
        new_state.interval = max(1, new_state.interval)
        
        logger.debug(
            f"Updated SM-2: quality={quality}, ef={new_state.ef:.2f}, "
            f"interval={new_state.interval}, repetitions={new_state.repetitions}"
        )
    
    return new_state


def calculate_next_review_date(current_date: datetime, interval_days: int) -> datetime:
    """
    Calculate next review date based on interval.
    
    Args:
        current_date: Current date/time
        interval_days: Interval in days
        
    Returns:
        Next review date
    """
    return current_date + timedelta(days=interval_days)


def get_initial_sm2_state() -> SM2State:
    """
    Get initial SM-2 state for a new item.
    
    Returns:
        Initial SM-2 state
    """
    return SM2State(ef=2.5, interval=1, repetitions=0)

