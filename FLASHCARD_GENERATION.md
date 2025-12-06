# 📝 Flashcard Generation Feature

## Overview

Users can now automatically generate flashcards from their study material! No need to manually create each card one by one.

## How to Use

### Method 1: Q&A Format (Recommended)

1. Go to **"Create Flashcards"** page
2. Select **"Q&A Format"**
3. Enter your topic/category
4. Paste your content in this format:
   ```
   Q: What is React?
   A: A JavaScript library for building user interfaces
   
   Q: What is a component?
   A: A reusable piece of UI code
   ```
5. Click **"Generate Flashcards"**

**Supported Formats:**
- `Q: ... A: ...`
- `Question: ... Answer: ...`
- Multi-line questions and answers are supported

**Note**: The parsing has been improved to correctly extract ALL flashcards from your input. If you create 12 Q&A pairs, all 12 will be generated!

### Method 2: AI Generation from Notes

1. Go to **"Create Flashcards"** page
2. Select **"AI Generation from Notes"**
3. Enter your topic/category
4. Select number of flashcards to generate (5-50)
5. Paste your study notes (unstructured text)
6. Click **"Generate Flashcards with AI"**

**What it does:**
- Extracts definitions (X is Y, X means Y)
- Identifies key concepts
- Generates question-answer pairs automatically

## Example Input

### Q&A Format:
```
Q: What is React?
A: A JavaScript library for building user interfaces

Q: What is a component?
A: A reusable piece of UI code

Q: What is JSX?
A: JavaScript XML - syntax extension for JavaScript
```

### AI Generation Input:
```
React is a JavaScript library for building user interfaces.
Components are reusable pieces of UI code.
JSX is a syntax extension for JavaScript.
State is data that changes over time in a component.
Props are properties passed to components.
```

## Features

- ✅ **Automatic parsing** - No manual formatting needed
- ✅ **Topic organization** - Cards are organized by topic
- ✅ **Preview** - See generated cards before saving
- ✅ **Validation** - Only valid cards are created
- ✅ **Integration** - Generated cards work with spaced repetition

## Tips

1. **Be specific**: Clear questions and answers work best
2. **Use topics**: Organize cards by subject for easier study
3. **Review preview**: Check the preview before finalizing
4. **Start small**: Test with a few cards first

## Technical Details

- **Q&A Format**: Line-by-line parsing with pattern matching
- **AI Generation**: Definition extraction and concept identification
- **Validation**: Minimum length checks, format validation
- **Storage**: Cards are saved with default difficulty (0.5)

## API Endpoint

```
POST /user/{user_id}/generate-flashcards

Request:
{
  "topic": "React Basics",
  "content": "Q: ... A: ...",
  "generation_method": "qa_format",  // or "ai_generated"
  "num_cards": 10  // optional, for AI generation
}

Response:
{
  "cards_created": 5,
  "topic": "React Basics",
  "preview": [
    {"question": "...", "answer": "..."}
  ]
}
```

---

**Happy studying! 🎓**

