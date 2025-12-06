"""Synthetic data generation for training and demo purposes."""

from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import random
import pandas as pd
import numpy as np
from pathlib import Path
import yaml

from src.db.models import User, Item, ItemState, StudyLog, UserStats
from src.db.database import get_db_session, init_db
from src.core.sm2 import update_sm2, SM2State, get_initial_sm2_state
from src.utils.logger import logger


def load_config() -> dict:
    """Load configuration from config.yaml."""
    config_path = Path(__file__).parent.parent.parent / "configs" / "config.yaml"
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def generate_synthetic_data(
    n_users: int = 100,
    n_items_per_user: int = 50,
    n_reviews_per_item: int = 20,
    seed: Optional[int] = None,
) -> pd.DataFrame:
    """
    Generate synthetic training data.
    
    Args:
        n_users: Number of synthetic users
        n_items_per_user: Number of items per user
        n_reviews_per_item: Number of reviews per item
        seed: Random seed for reproducibility
        
    Returns:
        DataFrame with synthetic training data
    """
    if seed is not None:
        np.random.seed(seed)
        random.seed(seed)
    
    config = load_config()
    synthetic_config = config.get("synthetic", {})
    n_users = synthetic_config.get("n_users", n_users)
    n_items_per_user = synthetic_config.get("n_items_per_user", n_items_per_user)
    n_reviews_per_item = synthetic_config.get("n_reviews_per_item", n_reviews_per_item)
    seed = synthetic_config.get("seed", seed)
    
    logger.info(f"Generating synthetic data: {n_users} users, {n_items_per_user} items/user, {n_reviews_per_item} reviews/item")
    
    data_rows = []
    base_time = datetime(2024, 1, 1)
    
    for user_id in range(n_users):
        user_accuracy = np.random.beta(2, 2)  # User skill level
        
        for item_id in range(n_items_per_user):
            item_difficulty = np.random.beta(2, 2)  # Item difficulty
            sm2_state = get_initial_sm2_state()
            last_review_time = base_time
            
            for review_num in range(n_reviews_per_item):
                # Calculate time since last review
                if review_num > 0:
                    days_since = sm2_state.interval
                    review_time = last_review_time + timedelta(days=days_since)
                else:
                    days_since = 0
                    review_time = base_time
                
                # Simulate quality based on difficulty, user skill, and time
                time_factor = 1.0 / (1.0 + days_since * 0.1)  # Forgetting curve
                quality_prob = user_accuracy * (1 - item_difficulty) * time_factor
                quality = np.random.choice(
                    [0, 1, 2, 3, 4, 5],
                    p=[
                        max(0, 1 - quality_prob - 0.3),
                        max(0, 0.1 - quality_prob * 0.1),
                        max(0, 0.1 - quality_prob * 0.1),
                        quality_prob * 0.2,
                        quality_prob * 0.4,
                        quality_prob * 0.4,
                    ],
                )
                quality = max(0, min(5, quality))
                
                # Response time (inversely related to quality)
                response_time = np.random.exponential(5.0 / (quality + 1))
                
                # Calculate rolling accuracy (last 10 reviews)
                # Simplified: use user_accuracy with noise
                rolling_accuracy = user_accuracy + np.random.normal(0, 0.1)
                rolling_accuracy = max(0, min(1, rolling_accuracy))
                
                # Extract features
                features = {
                    "time_since_last_review": days_since,
                    "previous_interval": sm2_state.interval,
                    "repetitions_count": sm2_state.repetitions,
                    "last_quality": quality if review_num == 0 else (quality + 2) / 2,  # Previous quality
                    "rolling_accuracy": rolling_accuracy,
                    "response_time": min(response_time, 60.0) / 60.0,  # Normalize
                    "item_difficulty": item_difficulty,
                    "user_accuracy": user_accuracy,
                    "hour_of_day": review_time.hour / 23.0,
                    "day_of_week": review_time.weekday() / 6.0,
                }
                
                # Target: recall = 1 if quality >= 3
                recall = 1 if quality >= 3 else 0
                
                # Add to data
                row = features.copy()
                row["recall"] = recall
                row["user_id"] = user_id
                row["item_id"] = item_id
                row["review_num"] = review_num
                data_rows.append(row)
                
                # Update SM-2 state
                sm2_state = update_sm2(quality, sm2_state)
                last_review_time = review_time
    
    df = pd.DataFrame(data_rows)
    logger.info(f"Generated {len(df)} synthetic data rows")
    
    return df


def save_synthetic_data(df: pd.DataFrame, output_path: str) -> None:
    """
    Save synthetic data to CSV file.
    
    Args:
        df: DataFrame to save
        output_path: Output file path
    """
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    logger.info(f"Saved synthetic data to {output_path}")


def create_demo_user() -> Dict[str, Any]:
    """
    Create a demo user with 20 items for testing.
    
    Returns:
        Dictionary with user_id and items_created count
    """
    db = get_db_session()
    try:
        # Initialize database if needed
        init_db()
        
        # Create demo user
        demo_user = User(name="Demo User")
        db.add(demo_user)
        db.flush()
        
        # Create 20 items with topics
        items_data = [
            ("React Basics", "What is React?", "A JavaScript library for building user interfaces"),
            ("React Basics", "What is a component?", "A reusable piece of UI code"),
            ("React Basics", "What is JSX?", "JavaScript XML - syntax extension for JavaScript"),
            ("React Basics", "What is state?", "Data that changes over time in a component"),
            ("React Basics", "What is props?", "Properties passed to components"),
            ("React Hooks", "What is useEffect?", "Hook for side effects in functional components"),
            ("React Hooks", "What is useState?", "Hook for managing state in functional components"),
            ("React Concepts", "What is virtual DOM?", "In-memory representation of the real DOM"),
            ("React Concepts", "What is reconciliation?", "Process of updating the DOM efficiently"),
            ("React Concepts", "What is a key prop?", "Unique identifier for list items"),
            ("Redux", "What is Redux?", "State management library for JavaScript apps"),
            ("Redux", "What is a reducer?", "Pure function that updates state"),
            ("Redux", "What is an action?", "Object describing what happened"),
            ("Redux", "What is middleware?", "Code that runs between dispatch and reducer"),
            ("TypeScript", "What is TypeScript?", "Typed superset of JavaScript"),
            ("TypeScript", "What is an interface?", "Contract defining object structure"),
            ("TypeScript", "What is a type?", "Type definition in TypeScript"),
            ("JavaScript", "What is async/await?", "Syntax for handling promises"),
            ("JavaScript", "What is a promise?", "Object representing async operation result"),
            ("JavaScript", "What is closure?", "Function with access to outer scope variables"),
        ]
        
        items_created = 0
        for topic, front, back in items_data:
            # Random difficulty
            difficulty = random.uniform(0.3, 0.8)
            
            item = Item(
                user_id=demo_user.id,
                front=front,
                back=back,
                difficulty=difficulty,
                topic=topic,
            )
            db.add(item)
            db.flush()
            
            # Create initial item state
            item_state = ItemState(
                item_id=item.id,
                ef=2.5,
                interval=1,
                repetitions=0,
            )
            db.add(item_state)
            items_created += 1
        
        # Create user stats
        user_stats = UserStats(
            user_id=demo_user.id,
            streak=0,
            avg_accuracy=0.0,
            reviews_completed=0,
        )
        db.add(user_stats)
        
        db.commit()
        
        logger.info(f"Created demo user {demo_user.id} with {items_created} items")
        
        return {
            "user_id": demo_user.id,
            "items_created": items_created,
        }
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating demo user: {e}")
        raise
    finally:
        db.close()

