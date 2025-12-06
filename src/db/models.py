"""SQLAlchemy ORM models for the Adaptive Study Planner database."""

from datetime import datetime, date
from typing import Optional
from sqlalchemy import (
    Column,
    Integer,
    Float,
    String,
    DateTime,
    Date,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class User(Base):
    """User model representing a study planner user."""

    __tablename__ = "users"

    id: int = Column(Integer, primary_key=True, index=True)
    name: str = Column(String, nullable=False)
    created_at: datetime = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    items = relationship("Item", back_populates="user", cascade="all, delete-orphan")
    study_logs = relationship("StudyLog", back_populates="user", cascade="all, delete-orphan")
    stats = relationship("UserStats", back_populates="user", uselist=False, cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, name='{self.name}')>"


class Item(Base):
    """Item model representing a flashcard/study item."""

    __tablename__ = "items"

    id: int = Column(Integer, primary_key=True, index=True)
    user_id: int = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    front: str = Column(String, nullable=False)
    back: str = Column(String, nullable=False)
    difficulty: float = Column(Float, default=0.5, nullable=False)
    topic: str = Column(String, default="General", nullable=False, index=True)
    created_at: datetime = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="items")
    state = relationship("ItemState", back_populates="item", uselist=False, cascade="all, delete-orphan")
    study_logs = relationship("StudyLog", back_populates="item", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Item(id={self.id}, user_id={self.user_id}, front='{self.front[:30]}...')>"


class ItemState(Base):
    """ItemState model tracking SM-2 algorithm state for each item."""

    __tablename__ = "item_state"

    id: int = Column(Integer, primary_key=True, index=True)
    item_id: int = Column(
        Integer, ForeignKey("items.id"), nullable=False, unique=True, index=True
    )
    ef: float = Column(Float, default=2.5, nullable=False)  # Ease factor
    interval: int = Column(Integer, default=1, nullable=False)  # Days
    repetitions: int = Column(Integer, default=0, nullable=False)
    last_seen: Optional[datetime] = Column(DateTime, nullable=True)
    due: Optional[datetime] = Column(DateTime, nullable=True, index=True)

    # Relationships
    item = relationship("Item", back_populates="state")

    def __repr__(self) -> str:
        return f"<ItemState(item_id={self.item_id}, ef={self.ef}, interval={self.interval}, repetitions={self.repetitions})>"


class StudyLog(Base):
    """StudyLog model tracking each review session."""

    __tablename__ = "study_logs"

    id: int = Column(Integer, primary_key=True, index=True)
    item_id: int = Column(Integer, ForeignKey("items.id"), nullable=False, index=True)
    user_id: int = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    timestamp: datetime = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    quality: int = Column(Integer, nullable=False)
    response_time: Optional[float] = Column(Float, nullable=True)  # Seconds
    predicted_recall: Optional[float] = Column(Float, nullable=True)  # 0.0-1.0

    # Constraints
    __table_args__ = (
        CheckConstraint("quality >= 0 AND quality <= 5", name="check_quality_range"),
        CheckConstraint(
            "predicted_recall IS NULL OR (predicted_recall >= 0.0 AND predicted_recall <= 1.0)",
            name="check_predicted_recall_range",
        ),
    )

    # Relationships
    item = relationship("Item", back_populates="study_logs")
    user = relationship("User", back_populates="study_logs")

    def __repr__(self) -> str:
        return f"<StudyLog(id={self.id}, item_id={self.item_id}, quality={self.quality}, timestamp={self.timestamp})>"


class UserStats(Base):
    """UserStats model tracking aggregated user statistics."""

    __tablename__ = "user_stats"

    user_id: int = Column(Integer, ForeignKey("users.id"), primary_key=True, index=True)
    streak: int = Column(Integer, default=0, nullable=False)
    avg_accuracy: float = Column(Float, default=0.0, nullable=False)
    reviews_completed: int = Column(Integer, default=0, nullable=False)
    last_study_date: Optional[date] = Column(Date, nullable=True)

    # Relationships
    user = relationship("User", back_populates="stats")

    def __repr__(self) -> str:
        return f"<UserStats(user_id={self.user_id}, streak={self.streak}, avg_accuracy={self.avg_accuracy}, reviews_completed={self.reviews_completed})>"

