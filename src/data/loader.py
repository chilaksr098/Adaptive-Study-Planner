"""Data loading utilities for training and inference."""

from typing import List, Optional
import pandas as pd
from pathlib import Path
import os

from src.utils.logger import logger


def load_training_data(data_path: str) -> pd.DataFrame:
    """
    Load training data from CSV file.
    
    Args:
        data_path: Path to CSV file
        
    Returns:
        DataFrame with training data
        
    Raises:
        FileNotFoundError: If data file doesn't exist
    """
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Training data file not found: {data_path}")
    
    try:
        df = pd.read_csv(data_path)
        logger.info(f"Loaded {len(df)} rows from {data_path}")
        return df
    except Exception as e:
        logger.error(f"Error loading training data from {data_path}: {e}")
        raise


def load_processed_data(data_path: str) -> pd.DataFrame:
    """
    Load processed/preprocessed data from CSV file.
    
    Args:
        data_path: Path to CSV file
        
    Returns:
        DataFrame with processed data
    """
    return load_training_data(data_path)  # Same implementation


def validate_training_data(df: pd.DataFrame, required_columns: Optional[List[str]] = None) -> bool:
    """
    Validate training data format.
    
    Args:
        df: DataFrame to validate
        required_columns: List of required column names
        
    Returns:
        True if valid, raises ValueError if invalid
    """
    if required_columns is None:
        required_columns = [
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
            "recall",  # Target variable
        ]
    
    missing_columns = set(required_columns) - set(df.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")
    
    if len(df) == 0:
        raise ValueError("DataFrame is empty")
    
    logger.info(f"Training data validation passed: {len(df)} rows, {len(df.columns)} columns")
    return True

