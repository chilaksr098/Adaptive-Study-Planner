# Adaptive Study Planner - Architecture Plan

## 🏗️ System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                             │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │         Streamlit Web Interface (Frontend)                │   │
│  │  - Home Page (Demo Login)                                 │   │
│  │  - Study Session (Card Review)                            │   │
│  │  - Dashboard (Analytics & Stats)                          │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP/REST
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                         API LAYER                                │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              FastAPI Application                          │   │
│  │  - /init_demo          (Initialize demo data)             │   │
│  │  - /users              (User management)                  │   │
│  │  - DELETE /users/{id}  (Delete user)                      │   │
│  │  - /user/{id}/queue    (Get study queue)                  │   │
│  │  - /user/{id}/answer   (Submit review)                    │   │
│  │  - /user/{id}/stats    (User statistics)                  │   │
│  │  - /user/{id}/topics   (Get topics)                       │   │
│  │  - DELETE /user/{id}/topics/{topic} (Delete topic)        │   │
│  │  - /user/{id}/generate-flashcards (Create flashcards)     │   │
│  │  - /user/{id}/analytics/retention (Retention curve)       │   │
│  │  - /user/{id}/analytics/accuracy (Accuracy trend)         │   │
│  │  - /explain/{item_id}  (Scheduler explanation)            │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   CORE       │    │   SERVICES   │    │   DATA       │
│   LAYER      │    │   LAYER      │    │   LAYER      │
├──────────────┤    ├──────────────┤    ├──────────────┤
│ scheduler.py │    │ analytics.py │    │ database.py  │
│ features.py  │    │ study_       │    │ models.py    │
│ recall_      │    │ session.py   │    │              │
│ model.py     │    │              │    │              │
│ sm2.py       │    │              │    │              │
└──────────────┘    └──────────────┘    └──────────────┘
        │                     │                     │
        └─────────────────────┼─────────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │   DATABASE       │
                    │   (SQLite)       │
                    │                  │
                    │  - USERS         │
                    │  - ITEMS         │
                    │  - ITEM_STATE    │
                    │  - STUDY_LOGS    │
                    │  - USER_STATS    │
                    └──────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │   ML PIPELINE    │
                    │                  │
                    │  - Feature       │
                    │    Engineering   │
                    │  - XGBoost       │
                    │    Model         │
                    │  - Calibration   │
                    │  - Prediction    │
                    └──────────────────┘
```

## 📊 Component Responsibilities

### 1. **API Layer** (`src/api/app.py`)
- **Responsibilities:**
  - Handle HTTP requests/responses
  - Request validation and error handling
  - Route requests to appropriate services
  - Serialize/deserialize data
  - Authentication (if needed)

### 2. **Core Scheduler** (`src/core/scheduler.py`)
- **Responsibilities:**
  - Implement hybrid scheduling algorithm (SM-2 + ML)
  - Calculate priority scores for items
  - Select next items to review (recommend_next_items)
  - Generate explanations for scheduling decisions
  - Handle overdue items with hard deadlines

### 3. **SM-2 Algorithm** (`src/core/sm2.py`)
- **Responsibilities:**
  - Calculate ease factor (EF) updates
  - Compute intervals based on quality
  - Update repetition counts
  - Pure SM-2 logic (no ML adjustments)

### 4. **Feature Engineering** (`src/core/features.py`)
- **Responsibilities:**
  - Extract all 10 required features from user/item data
  - Normalize and preprocess features
  - Handle missing values
  - Feature validation

### 5. **ML Model** (`src/core/recall_model.py`)
- **Responsibilities:**
  - Load trained model from disk
  - Predict recall probability
  - Apply calibration (Platt scaling/isotonic)
  - Handle model versioning

### 6. **Database Layer** (`src/db/`)
- **Responsibilities:**
  - SQLAlchemy ORM models
  - Database connection management
  - CRUD operations
  - Query optimization

### 7. **Services Layer** (`src/services/`)
- **Analytics Service:**
  - Compute retention curves
  - Calculate accuracy trends
  - Generate difficulty heatmaps
  - EF progression analysis
  
- **Study Session Service:**
  - Manage active study sessions
  - Track session state
  - Handle answer submissions

### 8. **Data Layer** (`src/data/`)
- **Loader:**
  - Load training data
  - Load user/item data
  
- **Synthetic Generator:**
  - Generate synthetic training data
  - Create demo users and items

### 9. **Web Interface** (`src/web/streamlit_app.py`)
- **Responsibilities:**
  - Render UI pages (Home, Study, Dashboard)
  - Handle user interactions
  - Call FastAPI endpoints asynchronously
  - Display charts and visualizations

## 🔌 API Contract

### Base URL: `http://localhost:8000`

### 1. POST `/init_demo`
**Purpose:** Initialize demo user with 20 items

**Request:**
```json
{}
```

**Response:**
```json
{
  "user_id": 1,
  "items_created": 20,
  "message": "Demo initialized successfully"
}
```

**Status Codes:**
- `200`: Success
- `500`: Server error

---

### 2. GET `/users`
**Purpose:** List all users

**Request:** None

**Response:**
```json
{
  "users": [
    {
      "id": 1,
      "name": "Demo User",
      "created_at": "2024-01-01T00:00:00"
    }
  ]
}
```

**Status Codes:**
- `200`: Success

---

### 3. POST `/users`
**Purpose:** Create a new user

**Request:**
```json
{
  "name": "John Doe"
}
```

**Response:**
```json
{
  "id": 1,
  "name": "John Doe",
  "created_at": "2024-01-01T00:00:00"
}
```

**Status Codes:**
- `201`: Created
- `400`: Validation error
- `500`: Server error

---

### 4. GET `/user/{user_id}/queue`
**Purpose:** Get next items to study

**Query Parameters:**
- `k` (optional, default=20): Number of items to return

**Response:**
```json
{
  "items": [
    {
      "item_id": 1,
      "front": "What is React?",
      "back": "A JavaScript library for building user interfaces",
      "priority": 0.85,
      "due_date": "2024-01-02T10:00:00",
      "predicted_recall": 0.45
    }
  ],
  "total_count": 20
}
```

**Status Codes:**
- `200`: Success
- `404`: User not found
- `500`: Server error

---

### 5. POST `/user/{user_id}/answer`
**Purpose:** Submit a review answer

**Request:**
```json
{
  "item_id": 1,
  "quality": 4,
  "response_time": 2.5
}
```

**Response:**
```json
{
  "item_id": 1,
  "updated_state": {
    "ef": 2.5,
    "interval": 6,
    "repetitions": 2,
    "next_review": "2024-01-08T10:00:00"
  },
  "user_stats": {
    "streak": 5,
    "avg_accuracy": 0.75,
    "reviews_completed": 100
  }
}
```

**Status Codes:**
- `200`: Success
- `400`: Validation error (quality must be 0-5)
- `404`: User or item not found
- `500`: Server error

---

### 6. GET `/user/{user_id}/stats`
**Purpose:** Get user learning statistics

**Response:**
```json
{
  "user_id": 1,
  "streak": 5,
  "avg_accuracy": 0.75,
  "reviews_completed": 100,
  "total_items": 20,
  "items_mastered": 5,
  "items_learning": 10,
  "items_new": 5,
  "daily_reviews": {
    "2024-01-01": 25,
    "2024-01-02": 30
  },
  "time_spent_minutes": 120
}
```

**Status Codes:**
- `200`: Success
- `404`: User not found
- `500`: Server error

---

### 7. GET `/user/{user_id}/topics`
**Purpose:** Get all topics for a user's items

**Response:**
```json
{
  "topics": ["React Basics", "JavaScript", "TypeScript"]
}
```

**Status Codes:**
- `200`: Success
- `404`: User not found
- `500`: Server error

---

### 8. DELETE `/user/{user_id}/topics/{topic}`
**Purpose:** Delete all items in a specific topic

**Response:**
```json
{
  "message": "Topic 'React Basics' deleted successfully",
  "items_deleted": 12,
  "topic": "React Basics"
}
```

**Status Codes:**
- `200`: Success
- `404`: User not found
- `500`: Server error

---

### 9. POST `/user/{user_id}/generate-flashcards`
**Purpose:** Generate flashcards from study material

**Request:**
```json
{
  "topic": "React Basics",
  "content": "Q: What is React?\nA: A JavaScript library...",
  "generation_method": "qa_format",
  "num_cards": 10
}
```

**Response:**
```json
{
  "cards_created": 12,
  "topic": "React Basics",
  "preview": [
    {"question": "What is React?", "answer": "A JavaScript library..."}
  ]
}
```

**Status Codes:**
- `200`: Success
- `400`: Invalid input or generation method
- `404`: User not found
- `500`: Server error

---

### 10. GET `/user/{user_id}/analytics/retention`
**Purpose:** Get retention curve data

**Response:**
```json
{
  "days": [0, 1, 2, 3, 5, 7],
  "retention_rate": [0.8, 0.75, 0.7, 0.65, 0.6, 0.55]
}
```

**Status Codes:**
- `200`: Success
- `404`: User not found
- `500`: Server error

---

### 11. GET `/user/{user_id}/analytics/accuracy`
**Purpose:** Get accuracy trend data

**Response:**
```json
{
  "dates": ["2024-01-01", "2024-01-02", "2024-01-03"],
  "accuracies": [0.75, 0.80, 0.82],
  "review_counts": [25, 30, 28]
}
```

**Status Codes:**
- `200`: Success
- `404`: User not found
- `500`: Server error

---

### 12. DELETE `/users/{user_id}`
**Purpose:** Delete a user and all associated data

**Response:**
```json
{
  "message": "User 1 deleted successfully",
  "user_id": 1
}
```

**Status Codes:**
- `200`: Success
- `404`: User not found
- `500`: Server error

---

### 13. GET `/explain/{item_id}`
**Purpose:** Get scheduler explanation for an item

**Response:**
```json
{
  "item_id": 1,
  "explanation": {
    "ml_probability": 0.45,
    "sm2_interval": 4,
    "adjusted_interval": 3,
    "priority_score": 0.85,
    "reason": "Item has low predicted recall (45%) and is overdue. SM-2 suggests 4 days, but ML-adjusted to 3 days due to difficulty."
  }
}
```

**Status Codes:**
- `200`: Success
- `404`: Item not found
- `500`: Server error

---

## 🗄️ Database Schema

### Table: `USERS`
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**SQLAlchemy Model:**
```python
class User(Base):
    id: int (PK)
    name: str
    created_at: datetime
```

---

### Table: `ITEMS`
```sql
CREATE TABLE items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    front TEXT NOT NULL,
    back TEXT NOT NULL,
    difficulty FLOAT DEFAULT 0.5,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

**SQLAlchemy Model:**
```python
class Item(Base):
    id: int (PK)
    user_id: int (FK -> users.id)
    front: str
    back: str
    difficulty: float (0.0-1.0)
    created_at: datetime
```

---

### Table: `ITEM_STATE`
```sql
CREATE TABLE item_state (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL UNIQUE,
    ef FLOAT DEFAULT 2.5,
    interval INTEGER DEFAULT 1,
    repetitions INTEGER DEFAULT 0,
    last_seen TIMESTAMP,
    due TIMESTAMP,
    FOREIGN KEY (item_id) REFERENCES items(id)
);
```

**SQLAlchemy Model:**
```python
class ItemState(Base):
    id: int (PK)
    item_id: int (FK -> items.id, UNIQUE)
    ef: float (default 2.5)
    interval: int (days, default 1)
    repetitions: int (default 0)
    last_seen: datetime (nullable)
    due: datetime (nullable)
```

---

### Table: `STUDY_LOGS`
```sql
CREATE TABLE study_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    quality INTEGER NOT NULL CHECK (quality >= 0 AND quality <= 5),
    response_time FLOAT,
    predicted_recall FLOAT,
    FOREIGN KEY (item_id) REFERENCES items(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

**SQLAlchemy Model:**
```python
class StudyLog(Base):
    id: int (PK)
    item_id: int (FK -> items.id)
    user_id: int (FK -> users.id)
    timestamp: datetime
    quality: int (0-5)
    response_time: float (seconds, nullable)
    predicted_recall: float (0.0-1.0, nullable)
```

---

### Table: `USER_STATS`
```sql
CREATE TABLE user_stats (
    user_id INTEGER PRIMARY KEY,
    streak INTEGER DEFAULT 0,
    avg_accuracy FLOAT DEFAULT 0.0,
    reviews_completed INTEGER DEFAULT 0,
    last_study_date DATE,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

**SQLAlchemy Model:**
```python
class UserStats(Base):
    user_id: int (PK, FK -> users.id)
    streak: int (default 0)
    avg_accuracy: float (default 0.0)
    reviews_completed: int (default 0)
    last_study_date: date (nullable)
```

---

## 🤖 ML Pipeline Overview

### Training Pipeline Flow:
```
1. Load Synthetic Data
   ↓
2. Feature Engineering
   - time_since_last_review
   - previous_interval
   - repetitions_count
   - last_quality
   - rolling_accuracy
   - response_time
   - item_difficulty
   - user_accuracy
   - hour_of_day
   - day_of_week
   ↓
3. Create Labels (recall = 1 if quality >= 3, else 0)
   ↓
4. Train Models
   - Logistic Regression (baseline)
   - XGBoost Classifier (main)
   ↓
5. Calibration
   - Platt Scaling or Isotonic Regression
   ↓
6. Evaluation
   - ROC Curve
   - PR Curve
   - Calibration Curve
   - Feature Importance
   ↓
7. Ablation Study
   - Remove each feature, retrain, compare
   ↓
8. Save Model
   - data/models/recall_model.joblib
```

### Inference Pipeline Flow:
```
1. Load Item + User Data
   ↓
2. Extract Features (features.py)
   ↓
3. Load Model (recall_model.py)
   ↓
4. Predict Recall Probability
   ↓
5. Apply Calibration
   ↓
6. Return p_recall ∈ [0, 1]
```

### Feature Definitions:

1. **time_since_last_review**: Days since last review (0 if never reviewed)
2. **previous_interval**: Last interval used (1 if first review)
3. **repetitions_count**: Number of successful reviews
4. **last_quality**: Quality score from last review (0-5, or 3 if never reviewed)
5. **rolling_accuracy**: Average quality over last 10 reviews (0-5 scale, normalized to 0-1)
6. **response_time**: Time to answer in seconds (normalized)
7. **item_difficulty**: Item's difficulty score (0-1)
8. **user_accuracy**: User's overall accuracy (0-1)
9. **hour_of_day**: Hour of day (0-23, normalized)
10. **day_of_week**: Day of week (0-6, normalized)

---

## ⏰ Scheduler Logic Flow

### Hybrid Scheduling Algorithm:

```
1. Get all items for user
   ↓
2. For each item:
   a. Calculate SM-2 interval (sm2.py)
   b. Extract features (features.py)
   c. Predict recall probability (recall_model.py)
   d. Calculate ML-adjusted interval:
      adjusted_interval = sm2_interval * (1 - p_recall * adjustment_factor)
   e. Calculate priority:
      priority = (1 - p_recall) * importance_weight
      where importance_weight = 1.0 + (overdue_days * 0.1)
   ↓
3. Sort by priority (descending)
   ↓
4. Apply hard deadline boost:
   - If item is overdue > 7 days: priority *= 2.0
   ↓
5. Return top k items
```

### SM-2 Algorithm Details:

```
Initialization:
- EF = 2.5
- interval = 1 day
- repetitions = 0

On Review (quality 0-5):
- If quality < 3:
    repetitions = 0
    interval = 1
- Else:
    repetitions += 1
    EF = EF + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    EF = max(1.3, EF)  # Minimum EF
    interval = interval * EF
    interval = max(1, round(interval))
```

### ML Adjustment Formula:

```
p_recall = ML model prediction (0-1)

If p_recall < 0.5:
    # Low confidence, reduce interval
    adjusted_interval = sm2_interval * (0.5 + p_recall)
Else:
    # High confidence, can extend slightly
    adjusted_interval = sm2_interval * (1.0 + (p_recall - 0.5) * 0.2)

# Ensure minimum interval of 1 day
adjusted_interval = max(1, round(adjusted_interval))
```

### Priority Scoring:

```
base_priority = 1 - p_recall

# Overdue boost
overdue_days = max(0, (current_time - due_date).days)
overdue_boost = 1.0 + (overdue_days * 0.1)

# Hard deadline boost (if overdue > 7 days)
if overdue_days > 7:
    overdue_boost *= 2.0

priority = base_priority * overdue_boost
```

---

## 🔄 Data Flow Diagram

```
User Action (Streamlit)
    ↓
HTTP Request (FastAPI)
    ↓
Service Layer
    ↓
Core Scheduler
    ├─→ SM-2 Calculator
    ├─→ Feature Extractor
    └─→ ML Model
    ↓
Database (Read/Write)
    ↓
Response (JSON)
    ↓
Streamlit UI Update
```

---

## 📦 Technology Stack

- **Backend:** FastAPI, SQLAlchemy, SQLite
- **ML:** scikit-learn, XGBoost, joblib
- **Frontend:** Streamlit
- **Testing:** pytest
- **Data Processing:** pandas, numpy
- **Visualization:** matplotlib, plotly

---

## 🔐 Error Handling Strategy

1. **API Level:** FastAPI exception handlers
2. **Service Level:** Try-catch with logging
3. **Database Level:** SQLAlchemy session rollback
4. **ML Level:** Model loading fallback, default predictions

---

## 📝 Logging Strategy

- **Levels:** DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Format:** Timestamp, Level, Module, Message
- **Output:** Console + File (logs/app.log)

---

## ⚙️ Configuration Management

- **File:** `configs/config.yaml`
- **Sections:**
  - Database settings
  - ML model paths
  - Scheduler parameters
  - API settings
  - Feature engineering parameters

---

## 🚀 Deployment Considerations

- **Development:** SQLite (file-based)
- **Production:** PostgreSQL (configurable)
- **Model Serving:** Load model at startup, cache in memory
- **API:** Uvicorn ASGI server
- **Frontend:** Streamlit standalone or embedded

---

## 📈 Performance Targets

- **API Response Time:** < 200ms (p95)
- **ML Prediction:** < 50ms
- **Database Queries:** < 100ms
- **Queue Generation:** < 500ms for 1000 items

---

## 🔄 Future Enhancements (Roadmap)

1. Multi-user authentication
2. Spaced repetition algorithm variants (FSRS, Anki)
3. Real-time collaborative studying
4. Mobile app (React Native)
5. Advanced analytics (retention prediction, optimal study times)
6. Export/import (Anki format)
7. Cloud deployment (Docker, Kubernetes)

