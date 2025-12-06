"""Database connection and session management."""

from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
import os
import yaml

from src.db.models import Base


def load_config() -> dict:
    """Load configuration from config.yaml."""
    config_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "configs", "config.yaml"
    )
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def get_database_url() -> str:
    """Get database URL from configuration."""
    config = load_config()
    db_url = config.get("database", {}).get("url", "sqlite:///./data/study_planner.db")
    
    # Ensure directory exists for SQLite
    if db_url.startswith("sqlite"):
        db_path = db_url.replace("sqlite:///", "")
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    return db_url


def create_database_engine():
    """Create SQLAlchemy engine with appropriate configuration."""
    db_url = get_database_url()
    config = load_config()
    db_config = config.get("database", {})
    
    # SQLite-specific configuration
    if db_url.startswith("sqlite"):
        engine = create_engine(
            db_url,
            connect_args={"check_same_thread": False} if "sqlite" in db_url else {},
            poolclass=StaticPool if "sqlite" in db_url else None,
            echo=db_config.get("echo", False),
        )
    else:
        engine = create_engine(
            db_url,
            pool_pre_ping=db_config.get("pool_pre_ping", True),
            echo=db_config.get("echo", False),
        )
    
    return engine


# Create engine and session factory
engine = create_database_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db() -> None:
    """Initialize database by creating all tables."""
    Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency function to get database session.
    
    Yields:
        Session: SQLAlchemy database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_db_session() -> Session:
    """
    Get a database session (for use outside FastAPI dependency injection).
    
    Returns:
        Session: SQLAlchemy database session
    """
    return SessionLocal()

