"""Service for generating flashcards from study material."""

import re
from typing import List, Tuple, Dict, Any
from src.utils.logger import logger


def parse_qa_format(content: str) -> List[Tuple[str, str]]:
    """
    Parse Q&A format text into flashcard pairs.
    
    Supports multiple formats:
    - Q: Question / A: Answer
    - Question: ... / Answer: ...
    - ? Question / ! Answer
    
    Args:
        content: Text content in Q&A format
        
    Returns:
        List of (question, answer) tuples
    """
    flashcards = []
    
    # Pattern 1: Q: ... A: ... format (most common)
    # This regex finds all Q: ... A: ... pairs, handling multiline content
    pattern1 = r'(?:^|\n)\s*(?:Q|Question)[:\s]+(.+?)(?:\n\s*(?:A|Answer)[:\s]+(.+?)(?=(?:\n\s*(?:Q|Question)[:\s]+)|$))'
    matches1 = re.findall(pattern1, content, re.DOTALL | re.IGNORECASE | re.MULTILINE)
    
    for question, answer in matches1:
        question = question.strip()
        answer = answer.strip()
        # Clean up newlines and extra spaces
        question = ' '.join(question.split())
        answer = ' '.join(answer.split())
        if question and answer and len(question) > 3 and len(answer) > 3:
            flashcards.append((question, answer))
    
    # Pattern 2: Line-by-line processing (for formats that don't match pattern 1)
    if not flashcards:
        lines = content.split('\n')
        current_question = None
        current_answer = None
        
        for line in lines:
            line = line.strip()
            if not line:
                # Empty line - save current pair if we have both
                if current_question and current_answer:
                    flashcards.append((current_question, current_answer))
                    current_question = None
                    current_answer = None
                continue
            
            # Check if line starts with Q: or Question:
            if re.match(r'^(Q|Question)[:\s]+', line, re.IGNORECASE):
                # Save previous pair if exists
                if current_question and current_answer:
                    flashcards.append((current_question, current_answer))
                # Extract question
                current_question = re.sub(r'^(Q|Question)[:\s]+', '', line, flags=re.IGNORECASE).strip()
                current_answer = None
            # Check if line starts with A: or Answer:
            elif re.match(r'^(A|Answer)[:\s]+', line, re.IGNORECASE):
                # Extract answer
                current_answer = re.sub(r'^(A|Answer)[:\s]+', '', line, flags=re.IGNORECASE).strip()
            # If we have a question but no answer marker, this might be continuation
            elif current_question and not current_answer:
                # This might be a continuation of the question
                current_question += " " + line
            # If we have both, this might be continuation of answer
            elif current_question and current_answer:
                current_answer += " " + line
        
        # Don't forget the last pair
        if current_question and current_answer:
            flashcards.append((current_question, current_answer))
    
    # Pattern 3: ? ... ! ... (alternative format)
    if not flashcards:
        pattern3 = r'\?\s*(.+?)\s*!\s*(.+?)(?=\?|$)'
        matches3 = re.findall(pattern3, content, re.DOTALL)
        for question, answer in matches3:
            question = question.strip()
            answer = answer.strip()
            question = ' '.join(question.split())
            answer = ' '.join(answer.split())
            if question and answer and len(question) > 3 and len(answer) > 3:
                flashcards.append((question, answer))
    
    # Pattern 4: Simple line-by-line (question on one line, answer on next)
    if not flashcards:
        lines = content.split('\n')
        i = 0
        while i < len(lines) - 1:
            line = lines[i].strip()
            next_line = lines[i + 1].strip() if i + 1 < len(lines) else ""
            
            # Check if line looks like a question
            if line and (line.endswith('?') or any(line.startswith(w) for w in ['What', 'How', 'Why', 'When', 'Where', 'Who', 'Which'])):
                if next_line and len(next_line) > 3:
                    flashcards.append((line, next_line))
                    i += 2
                    continue
            i += 1
    
    # Filter out invalid cards and clean them
    valid_flashcards = []
    for question, answer in flashcards:
        question = question.strip()
        answer = answer.strip()
        # Remove extra whitespace
        question = ' '.join(question.split())
        answer = ' '.join(answer.split())
        # Basic validation
        if question and answer and len(question) > 3 and len(answer) > 3:
            valid_flashcards.append((question, answer))
    
    logger.info(f"Parsed {len(valid_flashcards)} flashcards from Q&A format (from {len(flashcards)} raw pairs)")
    return valid_flashcards


def generate_from_notes_simple(content: str, num_cards: int = 10) -> List[Tuple[str, str]]:
    """
    Generate flashcards from unstructured notes using simple extraction.
    
    This is a basic implementation. For production, you'd want to use:
    - OpenAI API
    - Local LLM models
    - Advanced NLP
    
    Args:
        content: Study notes text
        num_cards: Target number of flashcards
        
    Returns:
        List of (question, answer) tuples
    """
    flashcards = []
    
    # Split into sentences
    sentences = re.split(r'[.!?]\s+', content)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
    
    # Extract definitions (X is Y, X means Y, etc.)
    definition_patterns = [
        r'([A-Z][^.!?]+?)\s+is\s+(.+?)(?:[.!]|$)',
        r'([A-Z][^.!?]+?)\s+means\s+(.+?)(?:[.!]|$)',
        r'([A-Z][^.!?]+?)\s+refers to\s+(.+?)(?:[.!]|$)',
        r'([A-Z][^.!?]+?)\s+are\s+(.+?)(?:[.!]|$)',
    ]
    
    for pattern in definition_patterns:
        matches = re.findall(pattern, content, re.IGNORECASE)
        for term, definition in matches:
            term = term.strip()
            definition = definition.strip()
            if term and definition and len(term) < 100 and len(definition) < 200:
                question = f"What is {term}?"
                flashcards.append((question, definition))
                if len(flashcards) >= num_cards:
                    break
        if len(flashcards) >= num_cards:
            break
    
    # Extract key concepts (capitalized words/phrases)
    if len(flashcards) < num_cards:
        # Find capitalized terms
        capitalized_terms = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b', content)
        unique_terms = list(set(capitalized_terms))[:num_cards - len(flashcards)]
        
        for term in unique_terms:
            if len(term) > 3 and len(term) < 50:
                # Find context around the term
                pattern = rf'\b{re.escape(term)}\b[^.!?]*[.!?]'
                matches = re.findall(pattern, content, re.IGNORECASE)
                if matches:
                    context = matches[0].strip()
                    question = f"What is {term}?"
                    answer = context[:200]  # Limit answer length
                    flashcards.append((question, answer))
                    if len(flashcards) >= num_cards:
                        break
    
    logger.info(f"Generated {len(flashcards)} flashcards from notes")
    return flashcards[:num_cards]


def validate_flashcard(question: str, answer: str) -> bool:
    """
    Validate that a flashcard pair is acceptable.
    
    Args:
        question: Question text
        answer: Answer text
        
    Returns:
        True if valid, False otherwise
    """
    if not question or not answer:
        return False
    
    if len(question) < 5 or len(answer) < 5:
        return False
    
    if len(question) > 500 or len(answer) > 1000:
        return False
    
    return True


def clean_flashcard(question: str, answer: str) -> Tuple[str, str]:
    """
    Clean and format flashcard text.
    
    Args:
        question: Question text
        answer: Answer text
        
    Returns:
        Cleaned (question, answer) tuple
    """
    # Remove extra whitespace
    question = ' '.join(question.split())
    answer = ' '.join(answer.split())
    
    # Remove leading/trailing punctuation
    question = question.strip('.,;:!?')
    answer = answer.strip('.,;:!?')
    
    # Ensure question ends with ?
    if not question.endswith('?'):
        question = question.rstrip('.!') + '?'
    
    return question, answer

