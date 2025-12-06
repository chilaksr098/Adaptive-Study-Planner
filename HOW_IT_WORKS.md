# 🔧 How It Works - Adaptive Study Planner

A detailed explanation of how the Adaptive Study Planner system works under the hood.

## Table of Contents

1. [System Overview](#system-overview)
2. [The Learning Problem](#the-learning-problem)
3. [Spaced Repetition Basics](#spaced-repetition-basics)
4. [SM-2 Algorithm](#sm-2-algorithm)
5. [Machine Learning Integration](#machine-learning-integration)
6. [The Hybrid Scheduler](#the-hybrid-scheduler)
7. [Complete Workflow](#complete-workflow)
8. [Feature Engineering](#feature-engineering)
9. [Priority Scoring](#priority-scoring)
10. [Example Scenarios](#example-scenarios)
11. [Topic Management](#topic-management)
12. [Analytics & Reporting](#analytics--reporting)

---

## System Overview

The Adaptive Study Planner is a **hybrid system** that combines:

1. **SM-2 Algorithm**: A proven spaced repetition algorithm
2. **Machine Learning**: XGBoost model that predicts recall probability
3. **Priority System**: Intelligent card selection based on urgency

```
User Studies Card
    ↓
Rate Performance (0-5)
    ↓
Update SM-2 State
    ↓
Extract Features
    ↓
Predict Recall Probability (ML)
    ↓
Calculate ML-Adjusted Interval
    ↓
Calculate Priority Score
    ↓
Schedule Next Review
```

---

## The Learning Problem

### The Forgetting Curve

Hermann Ebbinghaus discovered that we forget information over time:

```
Retention
  100% │
       │  ╱╲
   50% │ ╱  ╲
       │╱    ╲
    0% └──────┴──────┴──────┴──────
       1hr   1day   1week  1month
              Time
```

**Key Insight**: Reviewing just before you forget maximizes retention with minimal effort.

### The Challenge

- **Too early**: Waste time reviewing what you still remember
- **Too late**: Have to re-learn what you forgot
- **Just right**: Review at the optimal moment

**Problem**: How do we know when that optimal moment is?

---

## Spaced Repetition Basics

### What is Spaced Repetition?

Spaced repetition is a learning technique that increases intervals between reviews:

```
Review 1: Day 1
Review 2: Day 3 (interval = 2 days)
Review 3: Day 7 (interval = 4 days)
Review 4: Day 15 (interval = 8 days)
Review 5: Day 31 (interval = 16 days)
...
```

**Principle**: The better you remember, the longer the interval.

### Why It Works

1. **Active Recall**: Forcing yourself to remember strengthens memory
2. **Optimal Timing**: Reviewing at the right moment maximizes retention
3. **Efficient**: Focuses on material you're about to forget

---

## SM-2 Algorithm

The SM-2 (SuperMemo 2) algorithm is a proven spaced repetition method.

### State Variables

Each card has three key variables:

1. **EF (Ease Factor)**: How "easy" the card is (default: 2.5)
2. **Interval**: Days until next review (default: 1)
3. **Repetitions**: Number of successful reviews (default: 0)

### Algorithm Steps

**On Each Review**:

```
1. User rates quality (0-5)

2. If quality < 3:
     - Reset: repetitions = 0, interval = 1
   
3. Else (quality >= 3):
     - repetitions += 1
     - Update EF:
       EF = EF + (0.1 - (5 - quality) × (0.08 + (5 - quality) × 0.02))
       EF = max(1.3, EF)  // Minimum EF is 1.3
     
     - Calculate new interval:
       If repetitions == 1: interval = 1
       If repetitions == 2: interval = 6
       Else: interval = old_interval × EF
```

### Example

**Card: "What is React?"**

- **Initial State**: EF=2.5, interval=1, repetitions=0

- **Review 1** (Day 1, quality=4):
  - EF = 2.5 + (0.1 - 1×0.1) = 2.5
  - repetitions = 1
  - interval = 1 day
  - **Next review**: Day 2

- **Review 2** (Day 2, quality=5):
  - EF = 2.5 + (0.1 - 0×0.08) = 2.6
  - repetitions = 2
  - interval = 6 days
  - **Next review**: Day 8

- **Review 3** (Day 8, quality=4):
  - EF = 2.6 + (0.1 - 1×0.1) = 2.6
  - repetitions = 3
  - interval = 6 × 2.6 = 15.6 ≈ 16 days
  - **Next review**: Day 24

### Limitations of SM-2

1. **One-size-fits-all**: Same algorithm for everyone
2. **No context**: Doesn't consider item difficulty or user skill
3. **Reactive**: Only adjusts after you've already reviewed
4. **No prediction**: Can't predict when you'll forget

---

## Machine Learning Integration

### The ML Model

We use **XGBoost** (gradient boosting) to predict recall probability.

**Input**: 10 features about the user, item, and review history
**Output**: Probability of recall (0.0 to 1.0)

### Why XGBoost?

- Handles non-linear relationships
- Feature importance analysis
- Good performance on tabular data
- Fast inference (< 50ms)

### Model Training

1. **Generate Synthetic Data**:
   - 100 users
   - 50 items per user
   - 20 reviews per item
   - Simulates realistic learning patterns

2. **Feature Extraction**:
   - Extract 10 features for each review
   - Label: recall = 1 if quality >= 3, else 0

3. **Train Model**:
   - Split: 80% train, 20% test
   - Train XGBoost classifier
   - Calibrate probabilities (isotonic regression)

4. **Evaluate**:
   - ROC-AUC: ~0.85
   - PR-AUC: ~0.80
   - Well-calibrated probabilities

---

## The Hybrid Scheduler

### How SM-2 and ML Work Together

```
┌─────────────────────────────────────┐
│  User Reviews Card                  │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Update SM-2 State                  │
│  - Calculate new EF                 │
│  - Calculate SM-2 interval          │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Extract Features                   │
│  - Time since last review           │
│  - Previous interval                │
│  - Repetitions count                │
│  - Last quality                     │
│  - Rolling accuracy                 │
│  - Response time                    │
│  - Item difficulty                  │
│  - User accuracy                    │
│  - Hour of day                      │
│  - Day of week                      │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Predict Recall Probability (ML)    │
│  - XGBoost model                    │
│  - Output: 0.0 to 1.0               │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Calculate ML-Adjusted Interval     │
│  - If p_recall < 0.5:               │
│    interval = sm2_interval ×        │
│              (0.5 + p_recall)       │
│  - Else:                            │
│    interval = sm2_interval ×        │
│              (1.0 + (p_recall-0.5)  │
│              × 0.3)                 │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Calculate Priority Score           │
│  - priority = (1 - p_recall) ×      │
│              overdue_boost          │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│  Schedule Next Review               │
│  - Save to database                 │
│  - Update item state                │
└─────────────────────────────────────┘
```

### ML Adjustment Formula

The ML model adjusts the SM-2 interval:

**If predicted recall < 0.5** (likely to forget):
```
adjusted_interval = sm2_interval × (0.5 + p_recall)
```
- Reduces interval to review sooner
- Example: SM-2 says 10 days, ML predicts 0.3 → 8 days

**If predicted recall >= 0.5** (likely to remember):
```
adjusted_interval = sm2_interval × (1.0 + (p_recall - 0.5) × 0.3)
```
- Slightly extends interval
- Example: SM-2 says 10 days, ML predicts 0.8 → 10.9 days

**Why This Works**:
- Low probability → review sooner (catch before forgetting)
- High probability → can wait longer (don't waste time)

---

## Complete Workflow

### Scenario: User Reviews a Card

**Step 1: User Opens Study Session**
```
GET /user/1/queue?k=20
```
- System loads all user's items
- For each item:
  - Get SM-2 state
  - Extract features
  - Predict recall probability
  - Calculate priority
- Sort by priority (highest first)
- Return top 20 items

**Step 2: User Reviews Card**
- Front of card shown: "What is React?"
- User thinks, clicks "Reveal Answer"
- Back shown: "A JavaScript library..."
- User rates quality: 4 (Easy)

**Step 3: Submit Answer**
```
POST /user/1/answer
{
  "item_id": 1,
  "quality": 4,
  "response_time": 2.5
}
```

**Step 4: System Processing**
1. Get current SM-2 state:
   - EF = 2.5
   - interval = 1
   - repetitions = 0

2. Update SM-2:
   - quality = 4 (>= 3, so update)
   - EF = 2.5 + (0.1 - 1×0.1) = 2.5
   - repetitions = 1
   - new_interval = 1 day

3. Extract features:
   - time_since_last_review = 0 (first review)
   - previous_interval = 1
   - repetitions_count = 1
   - last_quality = 4
   - rolling_accuracy = 0.8
   - response_time = 2.5 / 60 = 0.042
   - item_difficulty = 0.5
   - user_accuracy = 0.75
   - hour_of_day = 14 / 23 = 0.61
   - day_of_week = 3 / 6 = 0.5

4. Predict recall:
   - ML model: p_recall = 0.72

5. Adjust interval:
   - p_recall = 0.72 (>= 0.5)
   - adjusted = 1 × (1.0 + (0.72 - 0.5) × 0.3)
   - adjusted = 1 × 1.066 = 1.066 ≈ 1 day

6. Calculate next review:
   - next_review = now + 1 day

7. Update database:
   - Save SM-2 state
   - Create study log
   - Update user stats

**Step 5: Response**
```json
{
  "item_id": 1,
  "updated_state": {
    "ef": 2.5,
    "interval": 1,
    "repetitions": 1,
    "next_review": "2024-12-06T21:45:00"
  },
  "user_stats": {
    "streak": 1,
    "avg_accuracy": 0.8,
    "reviews_completed": 1
  }
}
```

---

## Feature Engineering

### The 10 Features

**1. Time Since Last Review**
- Days since last review (0 if never reviewed)
- **Why**: Forgetting increases with time

**2. Previous Interval**
- Last interval used (1 if first review)
- **Why**: Longer intervals = harder to remember

**3. Repetitions Count**
- Number of successful reviews
- **Why**: More reviews = stronger memory

**4. Last Quality**
- Quality rating from last review (0-5, normalized to 0-1)
- **Why**: Recent performance predicts future

**5. Rolling Accuracy**
- Average quality over last 10 reviews (normalized)
- **Why**: Overall performance trend

**6. Response Time**
- Time to answer in seconds (normalized to 0-1)
- **Why**: Faster = better recall

**7. Item Difficulty**
- Item's difficulty score (0-1)
- **Why**: Harder items = lower recall

**8. User Accuracy**
- User's overall accuracy (0-1)
- **Why**: Skilled users recall better

**9. Hour of Day**
- Hour of day (0-23, normalized)
- **Why**: Optimal study times vary

**10. Day of Week**
- Day of week (0-6, normalized)
- **Why**: Weekly patterns in performance

### Feature Importance

From ablation studies, most important features:
1. Time since last review
2. Previous interval
3. Last quality
4. Item difficulty
5. User accuracy

---

## Priority Scoring

### How Cards Are Prioritized

When generating the study queue, cards are sorted by priority:

```
priority = (1 - p_recall) × overdue_boost
```

**Components**:

1. **Base Priority**: `(1 - p_recall)`
   - Low recall probability → high priority
   - High recall probability → low priority

2. **Overdue Boost**: `1.0 + (overdue_days × 0.1)`
   - Overdue cards get priority boost
   - Example: 5 days overdue → 1.5x boost

3. **Hard Deadline**: If overdue > 7 days
   - Multiplier: 2.0x
   - Ensures very overdue cards are reviewed

### Example Priority Calculation

**Card A**:
- p_recall = 0.3 (low)
- Due date: 2 days ago
- Priority = (1 - 0.3) × (1.0 + 2×0.1) = 0.7 × 1.2 = **0.84**

**Card B**:
- p_recall = 0.7 (high)
- Due date: today
- Priority = (1 - 0.7) × 1.0 = 0.3 × 1.0 = **0.30**

**Card A has higher priority** → appears first in queue

---

## Example Scenarios

### Scenario 1: New Card

**State**: Never reviewed
- SM-2: EF=2.5, interval=1, repetitions=0
- Features: time_since=0, previous_interval=1, repetitions=0
- ML: p_recall = 0.5 (default/neutral)
- Interval: 1 day (no adjustment needed)
- Priority: 0.5 (medium)

**Result**: Card appears in queue, scheduled for tomorrow

### Scenario 2: Easy Card (User Knows It Well)

**State**: Reviewed 5 times, all quality 5
- SM-2: EF=2.8, interval=30, repetitions=5
- Features: time_since=30, previous_interval=30, repetitions=5, last_quality=5
- ML: p_recall = 0.85 (high confidence)
- Interval: 30 × (1.0 + 0.35×0.3) = 33 days
- Priority: 0.15 (low)

**Result**: Card scheduled far in future, low priority

### Scenario 3: Difficult Card (User Struggles)

**State**: Reviewed 3 times, quality 2-3
- SM-2: EF=2.3, interval=5, repetitions=3
- Features: time_since=5, previous_interval=5, repetitions=3, last_quality=2
- ML: p_recall = 0.25 (low confidence)
- Interval: 5 × (0.5 + 0.25) = 3.75 ≈ 4 days
- Priority: 0.75 (high)

**Result**: Card scheduled sooner, high priority

### Scenario 4: Overdue Card

**State**: Due 10 days ago, last quality was 4
- SM-2: EF=2.6, interval=15, repetitions=4
- Features: time_since=25 (10 overdue + 15 interval), overdue=10
- ML: p_recall = 0.2 (very low - long time since review)
- Interval: 15 × (0.5 + 0.2) = 10.5 ≈ 11 days
- Priority: (1 - 0.2) × (1.0 + 10×0.1) × 2.0 = 0.8 × 2.0 × 2.0 = **3.2** (very high)

**Result**: Card gets highest priority, appears immediately

---

## Key Insights

### Why This Works

1. **Predictive, Not Reactive**: ML predicts forgetting before it happens
2. **Personalized**: Adapts to each user's learning patterns
3. **Efficient**: Focuses on cards you're about to forget
4. **Adaptive**: Learns from your performance over time

### The Magic Formula

```
Optimal Review Time = SM-2 Interval × ML Adjustment

Where ML Adjustment accounts for:
- Your personal learning speed
- Item difficulty
- Time of day effects
- Your recent performance trends
```

### Continuous Improvement

- More reviews → more data → better predictions
- System learns your patterns
- Gets more accurate over time

---

## Summary

The Adaptive Study Planner works by:

1. **Tracking** your performance with SM-2 algorithm
2. **Predicting** when you'll forget using ML
3. **Adjusting** intervals based on predictions
4. **Prioritizing** cards by urgency and difficulty
5. **Learning** from your patterns over time

The result: **Optimal learning with minimal effort** 🎓

---

---

## Topic Management

The system supports organizing flashcards by topic for better organization and focused study sessions.

### Topic Organization

- **Automatic Topic Assignment**: When creating flashcards, users assign a topic
- **Topic Filtering**: Study sessions can filter by topic to focus on specific subjects
- **Topic Deletion**: Users can delete entire topics, removing all associated flashcards

### How Topics Work

1. **Creating Flashcards with Topics**:
   - Each flashcard is assigned a topic during creation
   - Topics can be any string (e.g., "React Basics", "Biology", "History")
   - Default topic is "General" if not specified

2. **Filtering by Topic**:
   - The scheduler respects topic filters when building study queues
   - Users can study all topics or focus on specific ones
   - Queue automatically updates when topic selection changes

3. **Topic Deletion**:
   - Users can delete entire topics via the UI
   - Deletion removes all flashcards in that topic
   - Includes confirmation to prevent accidental deletion
   - Cascade deletion removes associated ItemState and StudyLog records

---

## Analytics & Reporting

The system provides comprehensive analytics to track learning progress and effectiveness.

### Dashboard Metrics

1. **Current Streak**: Consecutive days of study activity
2. **Average Accuracy**: Overall performance (0-100%)
3. **Reviews Completed**: Total number of flashcards reviewed
4. **Time Spent**: Total study time in minutes
5. **Item Status**: Breakdown of new, learning, and mastered items

### Analytics Charts

1. **Daily Reviews Chart**:
   - Shows review activity over the last 30 days
   - Helps track study consistency
   - Identifies activity patterns

2. **Accuracy Trend Over Time**:
   - Line chart showing learning accuracy progression
   - Tracks improvement over time
   - Helps identify learning trends

3. **Retention Curve**:
   - Shows how well information is retained over time
   - Tracks memory retention rates
   - Measures learning effectiveness

### How Analytics Work

- **Data Collection**: Every review action is logged with timestamp and quality rating
- **Real-time Updates**: Statistics update immediately after each review
- **Historical Tracking**: All data is preserved for trend analysis
- **API Endpoints**: Analytics data available via REST API for external analysis

---

For technical details, see [ARCHITECTURE.md](ARCHITECTURE.md)
For usage instructions, see [USER_GUIDE.md](USER_GUIDE.md)

