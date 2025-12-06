"""ML model loading and prediction for recall probability."""

from typing import Optional, Dict, Any
import os
import joblib
import numpy as np
from pathlib import Path
import yaml

from src.utils.logger import logger


class RecallModel:
    """Wrapper class for recall prediction model."""
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize recall model.
        
        Args:
            model_path: Path to saved model file
        """
        self.model = None
        self.calibrator = None
        self.feature_order = [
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
        self.is_loaded = False
        
        if model_path:
            self.load_model(model_path)
    
    def load_model(self, model_path: str) -> None:
        """
        Load model from file.
        
        Args:
            model_path: Path to model file
            
        Raises:
            FileNotFoundError: If model file doesn't exist
            ValueError: If model file is invalid
        """
        if not os.path.exists(model_path):
            logger.warning(f"Model file not found at {model_path}, using default predictions")
            self.is_loaded = False
            return
        
        try:
            model_data = joblib.load(model_path)
            
            # Handle different model storage formats
            if isinstance(model_data, dict):
                self.model = model_data.get("model")
                self.calibrator = model_data.get("calibrator")
                self.feature_order = model_data.get("feature_order", self.feature_order)
            else:
                # Assume it's just the model
                self.model = model_data
                self.calibrator = None
            
            self.is_loaded = True
            logger.info(f"Successfully loaded model from {model_path}")
            
        except Exception as e:
            logger.error(f"Error loading model from {model_path}: {e}")
            self.is_loaded = False
            raise
    
    def predict_recall(self, features: np.ndarray) -> float:
        """
        Predict recall probability.
        
        Args:
            features: Feature array of shape (1, n_features)
            
        Returns:
            Recall probability in range [0, 1]
        """
        if not self.is_loaded or self.model is None:
            # Default prediction: 0.5 (neutral)
            logger.debug("Model not loaded, using default prediction 0.5")
            return 0.5
        
        try:
            # Get probability of positive class (recall = 1)
            if hasattr(self.model, "predict_proba"):
                proba = self.model.predict_proba(features)[0, 1]
            else:
                # Fallback for models without predict_proba
                proba = 0.5
                logger.warning("Model does not support predict_proba, using default")
            
            # Apply calibration if available
            if self.calibrator is not None:
                proba = self.calibrator.predict(proba.reshape(-1, 1))[0]
                proba = np.clip(proba, 0.0, 1.0)
            
            return float(proba)
            
        except Exception as e:
            logger.error(f"Error predicting recall: {e}")
            return 0.5  # Default fallback


def load_model_from_config() -> RecallModel:
    """
    Load model using path from configuration.
    
    Returns:
        RecallModel instance
    """
    config_path = Path(__file__).parent.parent.parent / "configs" / "config.yaml"
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)
    
    model_path = config.get("model", {}).get("path", "data/models/recall_model.joblib")
    
    # Make path absolute if relative
    if not os.path.isabs(model_path):
        model_path = str(Path(__file__).parent.parent.parent / model_path)
    
    return RecallModel(model_path)


# Global model instance (lazy loaded)
_model_instance: Optional[RecallModel] = None


def get_model() -> RecallModel:
    """
    Get global model instance (singleton pattern).
    
    Returns:
        RecallModel instance
    """
    global _model_instance
    if _model_instance is None:
        _model_instance = load_model_from_config()
    return _model_instance

