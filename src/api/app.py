"""FastAPI application with all endpoints."""

from typing import List, Optional
from datetime import datetime
from fastapi import FastAPI, HTTPException, Depends, status, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from src.db.database import get_db, init_db
from src.db.models import User, UserStats
from src.core.scheduler import recommend_next_items, explain_schedule
from src.services.study_session import submit_answer
from src.services.analytics import (
    compute_retention_curve,
    compute_accuracy_trend,
    compute_difficulty_heatmap,
    compute_ef_progression,
    compute_daily_reviews,
    compute_time_spent,
)
from src.data.synthetic_generator import create_demo_user
from src.utils.logger import logger
import yaml
from pathlib import Path


def load_config() -> dict:
    """Load configuration from config.yaml."""
    config_path = Path(__file__).parent.parent.parent / "configs" / "config.yaml"
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


# Initialize FastAPI app
app = FastAPI(
    title="Adaptive Study Planner API",
    description="ML-powered spaced repetition system API",
    version="1.0.0",
)

# Configure CORS
config = load_config()
api_config = config.get("api", {})
cors_origins = api_config.get("cors_origins", ["http://localhost:8501"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database on application startup."""
    init_db()
    logger.info("FastAPI application started, database initialized")


# Pydantic models for request/response
class UserCreate(BaseModel):
    """User creation request model."""
    name: str = Field(..., min_length=1, max_length=100)


class UserResponse(BaseModel):
    """User response model."""
    id: int
    name: str
    created_at: datetime

    class Config:
        from_attributes = True


class AnswerRequest(BaseModel):
    """Answer submission request model."""
    item_id: int
    quality: int = Field(..., ge=0, le=5)
    response_time: Optional[float] = Field(None, ge=0)


class FlashcardGenerationRequest(BaseModel):
    """Flashcard generation request model."""
    topic: str = Field(..., min_length=1, max_length=100)
    content: str = Field(..., min_length=10)
    generation_method: str = Field(default="qa_format", pattern="^(qa_format|ai_generated)$")
    num_cards: Optional[int] = Field(None, ge=1, le=100)


class ItemQueueResponse(BaseModel):
    """Item queue response model."""
    item_id: int
    front: str
    back: str
    topic: str
    priority: float
    due_date: Optional[str]
    predicted_recall: float


class QueueResponse(BaseModel):
    """Queue response model."""
    items: List[ItemQueueResponse]
    total_count: int


class AnswerResponse(BaseModel):
    """Answer submission response model."""
    item_id: int
    updated_state: dict
    user_stats: dict


class ExplanationResponse(BaseModel):
    """Scheduler explanation response model."""
    item_id: int
    explanation: dict


class StatsResponse(BaseModel):
    """User statistics response model."""
    user_id: int
    streak: int
    avg_accuracy: float
    reviews_completed: int
    total_items: int
    items_mastered: int
    items_learning: int
    items_new: int
    daily_reviews: dict
    time_spent_minutes: float


# API Endpoints

@app.post("/init_demo", status_code=status.HTTP_200_OK)
async def init_demo() -> dict:
    """
    Initialize demo user with 20 items.
    
    Returns:
        Dictionary with user_id and items_created
    """
    try:
        result = create_demo_user()
        return {
            "user_id": result["user_id"],
            "items_created": result["items_created"],
            "message": "Demo initialized successfully",
        }
    except Exception as e:
        logger.error(f"Error initializing demo: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/users", response_model=List[UserResponse])
async def list_users(db: Session = Depends(get_db)) -> List[UserResponse]:
    """
    List all users.
    
    Returns:
        List of all users
    """
    try:
        users = db.query(User).all()
        return [UserResponse.from_orm(user) for user in users]
    except Exception as e:
        logger.error(f"Error listing users: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/users", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
async def create_user(user_data: UserCreate, db: Session = Depends(get_db)) -> UserResponse:
    """
    Create a new user.
    
    Args:
        user_data: User creation data
        db: Database session
        
    Returns:
        Created user
    """
    try:
        # Create user
        user = User(name=user_data.name)
        db.add(user)
        db.flush()
        
        # Create user stats
        user_stats = UserStats(
            user_id=user.id,
            streak=0,
            avg_accuracy=0.0,
            reviews_completed=0,
        )
        db.add(user_stats)
        db.commit()
        db.refresh(user)
        
        logger.info(f"Created user {user.id}: {user.name}")
        return UserResponse.from_orm(user)
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating user: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: Session = Depends(get_db)) -> UserResponse:
    """
    Get a specific user by ID.
    
    Args:
        user_id: User ID
        db: Database session
        
    Returns:
        User information
    """
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")
        return UserResponse.from_orm(user)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/users/{user_id}", status_code=status.HTTP_200_OK)
async def delete_user(user_id: int, db: Session = Depends(get_db)) -> dict:
    """
    Delete a user and all associated data.
    
    Args:
        user_id: User ID to delete
        db: Database session
        
    Returns:
        Success message
    """
    try:
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")
        
        # Delete user (cascade will handle related records)
        db.delete(user)
        db.commit()
        
        logger.info(f"Deleted user {user_id}")
        return {"message": f"User {user_id} deleted successfully", "user_id": user_id}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error deleting user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/user/{user_id}/queue", response_model=QueueResponse)
async def get_user_queue(
    user_id: int,
    k: int = 20,
    topic: Optional[str] = None,
    db: Session = Depends(get_db),
) -> QueueResponse:
    """
    Get next items to study for a user.
    
    Args:
        user_id: User ID
        k: Number of items to return (default: 20)
        db: Database session
        
    Returns:
        Queue of items to study
    """
    try:
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")
        
        # Get recommended items (get more if filtering by topic)
        items = recommend_next_items(user_id, k=k*2 if topic else k, db=db)
        
        # Filter by topic if specified
        if topic:
            items = [item for item in items if item.get("topic") == topic]
            items = items[:k]  # Limit to k items after filtering
        
        # Convert to response format
        queue_items = [
            ItemQueueResponse(
                item_id=item["item_id"],
                front=item["front"],
                back=item["back"],
                topic=item.get("topic", "General"),
                priority=item["priority"],
                due_date=item["due_date"],
                predicted_recall=item["predicted_recall"],
            )
            for item in items
        ]
        
        return QueueResponse(items=queue_items, total_count=len(queue_items))
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting queue for user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/user/{user_id}/answer", response_model=AnswerResponse)
async def submit_user_answer(
    user_id: int,
    answer: AnswerRequest,
    db: Session = Depends(get_db),
) -> AnswerResponse:
    """
    Submit an answer for a study item.
    
    Args:
        user_id: User ID
        answer: Answer data
        db: Database session
        
    Returns:
        Updated state and statistics
    """
    try:
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")
        
        # Submit answer
        result = submit_answer(
            user_id=user_id,
            item_id=answer.item_id,
            quality=answer.quality,
            response_time=answer.response_time,
            db=db,
        )
        
        return AnswerResponse(
            item_id=result["item_id"],
            updated_state=result["updated_state"],
            user_stats=result["user_stats"],
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error submitting answer: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/user/{user_id}/stats", response_model=StatsResponse)
async def get_user_stats(
    user_id: int,
    db: Session = Depends(get_db),
) -> StatsResponse:
    """
    Get user learning statistics.
    
    Args:
        user_id: User ID
        db: Database session
        
    Returns:
        User statistics
    """
    try:
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")
        
        # Get user stats
        user_stats = db.query(UserStats).filter(UserStats.user_id == user_id).first()
        if not user_stats:
            user_stats = UserStats(
                user_id=user_id,
                streak=0,
                avg_accuracy=0.0,
                reviews_completed=0,
            )
        
        # Get item counts
        from src.db.models import Item, ItemState
        total_items = db.query(Item).filter(Item.user_id == user_id).count()
        
        # Categorize items (simplified: based on repetitions)
        items_with_state = (
            db.query(Item, ItemState)
            .join(ItemState, Item.id == ItemState.item_id)
            .filter(Item.user_id == user_id)
            .all()
        )
        
        items_mastered = sum(1 for _, state in items_with_state if state.repetitions >= 5)
        items_learning = sum(1 for _, state in items_with_state if 1 <= state.repetitions < 5)
        items_new = total_items - items_mastered - items_learning
        
        # Get daily reviews
        daily_reviews_data = compute_daily_reviews(user_id, days=30, db=db)
        daily_reviews = dict(zip(daily_reviews_data["dates"], daily_reviews_data["counts"]))
        
        # Get time spent
        time_spent = compute_time_spent(user_id, db=db)
        
        return StatsResponse(
            user_id=user_id,
            streak=user_stats.streak,
            avg_accuracy=user_stats.avg_accuracy,
            reviews_completed=user_stats.reviews_completed,
            total_items=total_items,
            items_mastered=items_mastered,
            items_learning=items_learning,
            items_new=items_new,
            daily_reviews=daily_reviews,
            time_spent_minutes=time_spent,
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting stats for user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/explain/{item_id}", response_model=ExplanationResponse)
async def explain_item_schedule(
    item_id: int,
    user_id: int = Query(..., description="User ID"),
    db: Session = Depends(get_db),
) -> ExplanationResponse:
    """
    Get scheduler explanation for an item.
    
    Args:
        item_id: Item ID
        user_id: User ID (query parameter, required)
        db: Database session
        
    Returns:
        Scheduler explanation
    """
    try:
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")
        
        # Get explanation
        result = explain_schedule(item_id, user_id)
        
        return ExplanationResponse(
            item_id=result["item_id"],
            explanation=result["explanation"],
        )
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error explaining schedule for item {item_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/user/{user_id}/topics")
async def get_user_topics(
    user_id: int,
    db: Session = Depends(get_db),
) -> dict:
    """
    Get all topics for a user's items.
    
    Args:
        user_id: User ID
        db: Database session
        
    Returns:
        Dictionary with list of topics
    """
    try:
        from src.db.models import Item
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")
        
        # Get unique topics
        topics = db.query(Item.topic).filter(Item.user_id == user_id).distinct().all()
        topic_list = [topic[0] for topic in topics]
        
        return {"topics": sorted(topic_list)}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting topics for user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/user/{user_id}/topics/{topic}")
async def delete_topic(
    user_id: int,
    topic: str,
    db: Session = Depends(get_db),
) -> dict:
    """
    Delete all items in a specific topic for a user.
    
    Args:
        user_id: User ID
        topic: Topic name to delete
        db: Database session
        
    Returns:
        Success message with count of deleted items
    """
    try:
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")
        
        # Get items with this topic
        from src.db.models import Item, ItemState
        items = db.query(Item).filter(Item.user_id == user_id, Item.topic == topic).all()
        item_count = len(items)
        
        # Delete items (cascade will handle ItemState and StudyLog)
        for item in items:
            db.delete(item)
        
        db.commit()
        
        logger.info(f"Deleted {item_count} items in topic '{topic}' for user {user_id}")
        return {
            "message": f"Topic '{topic}' deleted successfully",
            "items_deleted": item_count,
            "topic": topic
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error deleting topic '{topic}' for user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/user/{user_id}/analytics/retention")
async def get_retention_curve(
    user_id: int,
    db: Session = Depends(get_db),
) -> dict:
    """Get retention curve data for a user."""
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")
        
        data = compute_retention_curve(user_id, db=db)
        return data
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting retention curve for user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/user/{user_id}/analytics/accuracy")
async def get_accuracy_trend(
    user_id: int,
    db: Session = Depends(get_db),
) -> dict:
    """Get accuracy trend data for a user."""
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")
        
        data = compute_accuracy_trend(user_id, db=db)
        return data
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting accuracy trend for user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/user/{user_id}/generate-flashcards")
async def generate_flashcards(
    user_id: int,
    request: FlashcardGenerationRequest,
    db: Session = Depends(get_db),
) -> dict:
    """
    Generate flashcards from study material.
    
    Args:
        user_id: User ID
        request: Flashcard generation request
        db: Database session
        
    Returns:
        Dictionary with number of cards created and preview
    """
    try:
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")
        
        from src.services.flashcard_generator import (
            parse_qa_format,
            generate_from_notes_simple,
            validate_flashcard,
            clean_flashcard,
        )
        from src.db.models import Item, ItemState
        
        flashcards = []
        
        # Generate flashcards based on method
        if request.generation_method == "qa_format":
            raw_flashcards = parse_qa_format(request.content)
        elif request.generation_method == "ai_generated":
            num_cards = request.num_cards or 10
            raw_flashcards = generate_from_notes_simple(request.content, num_cards)
        else:
            raise HTTPException(status_code=400, detail="Invalid generation method")
        
        # Clean and validate flashcards
        for question, answer in raw_flashcards:
            question, answer = clean_flashcard(question, answer)
            if validate_flashcard(question, answer):
                flashcards.append((question, answer))
        
        if not flashcards:
            raise HTTPException(
                status_code=400,
                detail="No valid flashcards could be generated. Please check your input format."
            )
        
        # Create items in database
        items_created = 0
        for question, answer in flashcards:
            item = Item(
                user_id=user_id,
                front=question,
                back=answer,
                topic=request.topic,
                difficulty=0.5,  # Default difficulty
            )
            db.add(item)
            db.flush()
            
            # Create initial state
            item_state = ItemState(
                item_id=item.id,
                ef=2.5,
                interval=1,
                repetitions=0,
            )
            db.add(item_state)
            items_created += 1
        
        db.commit()
        
        logger.info(f"Generated {items_created} flashcards for user {user_id} in topic '{request.topic}'")
        
        # Return preview (first 5 cards)
        preview = [(q, a) for q, a in flashcards[:5]]
        
        return {
            "cards_created": items_created,
            "topic": request.topic,
            "preview": [{"question": q, "answer": a} for q, a in preview],
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error generating flashcards: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
async def root() -> dict:
    """Root endpoint with API information."""
    return {
        "message": "Adaptive Study Planner API",
        "version": "1.0.0",
        "docs": "/docs",
    }

