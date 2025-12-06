# 📖 User Guide - Adaptive Study Planner

Complete guide on how to use the Adaptive Study Planner application.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Home Page](#home-page)
3. [Create Flashcards](#create-flashcards)
4. [Study Session](#study-session)
5. [Dashboard](#dashboard)
6. [Understanding Quality Ratings](#understanding-quality-ratings)
7. [Tips for Effective Learning](#tips-for-effective-learning)
8. [FAQ](#faq)

---

## Getting Started

### First Time Setup

1. **Start the Application**
   ```bash
   # Terminal 1: Start API
   ./start_api.sh
   
   # Terminal 2: Start Web Interface
   ./start_streamlit.sh
   ```

2. **Open Your Browser**
   - The Streamlit app will automatically open at `http://localhost:8501`
   - If not, manually navigate to that URL

3. **Create Your Account**
   - Click **"Initialize Demo Account"** on the Home page
   - Or enter an existing User ID if you have one

---

## Home Page

The Home page is your starting point.

### Features

- **App Overview**: Learn about the Adaptive Study Planner
- **Quick Start Button**: Create a demo account with 20 pre-loaded flashcards
- **User Login**: Access an existing account by entering your User ID
- **User List**: See all existing users in the system
- **User Management**: 
  - Login to any user account with the 🔑 Login button
  - Delete user accounts with the 🗑️ Delete button (with confirmation)
  - **Warning**: Deleting a user removes all their flashcards and data!

### Creating a Demo Account

1. Click the **"Initialize Demo Account"** button
2. Wait a few seconds for the account to be created
3. You'll see a success message with your User ID
4. The app will automatically log you in

### Logging In

1. Enter your User ID in the "Enter User ID" field
2. Click **"Login"**
3. You'll be redirected to the Study Session page

---

## Create Flashcards

The Create Flashcards page lets you automatically generate flashcards from your study material.

### Two Methods Available

#### Method 1: Q&A Format (Recommended)

**Best for**: Structured study material you've already organized

1. Select **"Q&A Format"** option
2. Enter a **Topic/Category** (e.g., "React Basics", "JavaScript")
3. Paste your content in this format:
   ```
   Q: What is React?
   A: A JavaScript library for building user interfaces
   
   Q: What is a component?
   A: A reusable piece of UI code
   ```
4. Click **"Generate Flashcards"**

**Supported Formats:**
- `Q: ... A: ...`
- `Question: ... Answer: ...`
- Multi-line questions and answers are supported

#### Method 2: AI Generation from Notes

**Best for**: Unstructured notes, textbook content, lecture notes

1. Select **"AI Generation from Notes"** option
2. Enter a **Topic/Category**
3. Select number of flashcards to generate (5-50)
4. Paste your study notes (any text format)
5. Click **"Generate Flashcards with AI"**

**What it does:**
- Extracts definitions (X is Y, X means Y)
- Identifies key concepts
- Generates question-answer pairs automatically

### After Generation

- **Preview**: See the first 5 generated cards
- **Automatic Integration**: Cards are automatically added to your study queue
- **Topic Organization**: Cards are organized by the topic you specified
- **Ready to Study**: Go to Study Session to start reviewing!

### Tips for Best Results

**Q&A Format:**
- Be clear and specific
- One question per card
- Keep answers concise but complete

**AI Generation:**
- Include definitions in your notes
- Use clear, structured sentences
- More content = better results

---

## Study Session

The Study Session page is where you review flashcards.

### Topic Management

You can organize and manage your flashcards by topic:

1. **Select a Topic**
   - Use the dropdown to filter flashcards by topic
   - Select "All Topics" to see all flashcards
   - The queue updates automatically when you change topics

2. **Delete a Topic** 🗑️
   - Click the **"❌ Delete Topic"** button next to the topic selector
   - Confirm deletion by clicking **"⚠️ Confirm"**
   - This will delete all flashcards in that topic
   - Use the "Manage Topics" expandable section to delete any topic
   - **Warning**: This action cannot be undone!

### Topic Selection

At the top of the page, you'll see a **topic selector dropdown**:
- Select **"All Topics"** to see all your flashcards
- Or choose a specific topic to focus on (e.g., "React Basics", "JavaScript")
- The queue automatically updates when you change topics

### Interface Overview

```
┌─────────────────────────────────────┐
│  📚 Select Topic: [All Topics ▼]    │
│  Progress: Item 1 of 20             │
│  [████░░░░░░░░░░░░░░░░] 5%          │
├─────────────────────────────────────┤
│                                     │
│  ┌─────────────────────────────┐   │
│  │  📚 React Basics            │   │
│  │                             │   │
│  │  What is React?             │   │
│  │                             │   │
│  │  [Reveal Answer]            │   │
│  └─────────────────────────────┘   │
│                                     │
└─────────────────────────────────────┘
```

**Note**: The flashcards now have a beautiful card-like design with gradient background!

### How to Study

1. **View the Question**
   - Read the front of the flashcard (the question)
   - Think about the answer

2. **Reveal the Answer**
   - Click the **"Reveal Answer"** button
   - The answer will appear below the question
   - You'll also see your predicted recall probability

3. **Rate Your Performance**
   - After revealing the answer, rate how well you remembered it
   - Use the quality buttons (0-5):
     - **0 (❌)**: Complete blackout - didn't remember at all
     - **1 (😕)**: Incorrect - remembered incorrectly
     - **2 (🤔)**: Hard - remembered with difficulty
     - **3 (😐)**: Good - remembered correctly
     - **4 (😊)**: Easy - remembered easily
     - **5 (🎉)**: Perfect - instant recall

4. **Submit Your Answer**
   - Click the quality button that matches your performance
   - Your answer is automatically saved
   - The next card will appear

### Understanding the Interface

- **Progress Bar**: Shows how many cards you've reviewed
- **Predicted Recall Probability**: ML model's prediction of how likely you are to remember this card
- **Next Review Time**: When this card will appear again (after submitting)

### Keyboard Shortcuts

- **Space**: Reveal answer
- **0-5**: Rate quality (0=blackout, 5=perfect)
- **N**: Next card
- **P**: Previous card

---

## Dashboard

The Dashboard shows your learning statistics and progress.

### Key Metrics

1. **Current Streak** 🔥
   - Number of consecutive days you've studied
   - Keep your streak alive by studying daily!

2. **Average Accuracy**
   - Your overall performance (0-100%)
   - Based on quality ratings (3+ = correct)

3. **Reviews Completed**
   - Total number of flashcards reviewed
   - Tracks your learning activity

4. **Time Spent**
   - Total time spent studying (in minutes)
   - Helps you track your learning investment

### Item Status

- **New Items**: Cards you haven't reviewed yet
- **Learning**: Cards you're actively studying (1-4 reviews)
- **Mastered**: Cards you've reviewed 5+ times successfully

### Charts and Analytics

The Dashboard includes comprehensive analytics:

1. **Daily Reviews Chart**
   - Bar chart showing reviews per day (last 30 days)
   - Track your study consistency
   - See your activity patterns

2. **Accuracy Trend Over Time** 📈
   - Line chart showing your learning accuracy over time
   - See how your performance improves
   - Identify learning trends

3. **Retention Curve** 🧠
   - Shows how well you retain information over time
   - Tracks memory retention rates
   - Helps understand your learning effectiveness

### Refreshing Data

Click the **"🔄 Refresh Dashboard"** button to update statistics and reload all charts.

---

## Understanding Quality Ratings

The quality rating system is crucial for effective spaced repetition.

### Rating Guide

| Rating | Meaning | When to Use |
|--------|---------|-------------|
| **0** ❌ | Complete blackout | You had no idea what the answer was |
| **1** 😕 | Incorrect | You tried but got it wrong |
| **2** 🤔 | Hard | You got it right but struggled |
| **3** 😐 | Good | You remembered correctly with some effort |
| **4** 😊 | Easy | You remembered easily |
| **5** 🎉 | Perfect | Instant, effortless recall |

### How Ratings Affect Scheduling

- **Low ratings (0-2)**: Card will appear again soon (1-6 days)
- **Medium ratings (3)**: Normal interval progression
- **High ratings (4-5)**: Longer intervals (weeks/months)

### Be Honest!

- Rate yourself honestly for best results
- The algorithm adapts to your actual performance
- Overrating leads to forgetting; underrating wastes time

---

## Tips for Effective Learning

### 1. Study Regularly

- **Daily practice** is more effective than cramming
- Even 10-15 minutes per day makes a difference
- Maintain your streak for motivation

### 2. Focus on Understanding

- Don't just memorize - understand the concepts
- Connect new information to what you already know
- Use the "why" behind each answer

### 3. Use Active Recall

- Try to recall the answer before revealing it
- Don't peek - give yourself a moment to think
- Active recall strengthens memory more than passive review

### 4. Review Difficult Cards More Often

- Cards rated 0-2 will appear more frequently
- This is intentional - difficult cards need more practice
- Trust the algorithm

### 5. Take Breaks

- Don't study for hours without breaks
- Use the Pomodoro Technique (25 min study, 5 min break)
- Quality over quantity

### 6. Review Before Bed

- Studies show reviewing before sleep improves retention
- Your brain consolidates memories during sleep
- End your day with a quick review session

### 7. Track Your Progress

- Check the Dashboard regularly
- Watch your accuracy improve over time
- Celebrate milestones (100 reviews, 7-day streak, etc.)

---

## FAQ

### How does the scheduling work?

The system uses a hybrid approach:
- **SM-2 Algorithm**: Traditional spaced repetition
- **ML Predictions**: Machine learning adjusts intervals based on your performance patterns
- **Priority Scoring**: Cards are prioritized by urgency and difficulty

### Why do some cards appear more often?

Cards appear more often if:
- You rated them poorly (0-2)
- They're overdue for review
- The ML model predicts low recall probability

### What if I rate a card incorrectly?

Don't worry! The system adapts:
- If you overrate, you'll see the card again soon when you forget
- If you underrate, you'll see it more often but will master it faster
- The algorithm learns from your patterns

### Can I skip cards?

Currently, you must rate each card to proceed. This ensures:
- All cards get reviewed
- The algorithm has complete data
- You don't skip difficult material

### How do I add my own flashcards?

Currently, the demo includes 20 pre-loaded cards. To add your own:
- Use the API directly (see API documentation)
- Or modify the demo user creation code

### What happens if I don't study for a while?

- Cards become "overdue"
- Overdue cards get higher priority
- The system will catch you up when you return

### Can I reset my progress?

Yes! You can:
- Create a new user account
- Or manually reset the database

### How accurate is the recall prediction?

The ML model predicts recall probability based on:
- Your past performance
- Card difficulty
- Time since last review
- Your overall accuracy

It's a prediction, not a guarantee - use it as a guide.

### Why is my accuracy low?

Low accuracy is normal when:
- You're learning new material
- Cards are difficult
- You're being honest with ratings

Focus on improvement over time, not absolute numbers.

---

## Troubleshooting

### The app won't start

1. Make sure both servers are running (API and Streamlit)
2. Check that ports 8000 and 8501 are available
3. Verify dependencies are installed: `pip install -r requirements.txt`

### I can't see my cards

1. Make sure you're logged in
2. Check that you have items in your account
3. Try refreshing the page

### The dashboard shows no data

1. Complete some study sessions first
2. Click "Refresh Dashboard"
3. Check that you're logged in as the correct user

### Cards aren't updating

1. Make sure you're submitting answers (clicking quality buttons)
2. Check your internet connection (if using remote API)
3. Try logging out and back in

---

## Getting Help

- **Documentation**: See README.md for technical details
- **API Docs**: Visit http://localhost:8000/docs when API is running
- **Architecture**: See ARCHITECTURE.md for system design

---

**Happy Learning! 🎓**

Remember: Consistency beats intensity. Study a little every day for the best results!

