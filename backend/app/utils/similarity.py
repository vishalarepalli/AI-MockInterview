import re
import difflib
from typing import List, Set

STOP_WORDS: Set[str] = {
    "what", "is", "are", "the", "difference", "differences", "between", "explain",
    "how", "does", "do", "can", "you", "describe", "discuss", "in", "a", "an",
    "and", "or", "to", "of", "for", "with", "about", "provide", "example", "when",
    "would", "use", "why", "work", "works", "under", "hood", "please", "briefly"
}

def normalize_text(text: str) -> str:
    """Normalize text by lowercasing, removing punctuation and trimming."""
    if not text:
        return ""
    # Lowercase
    cleaned = text.lower()
    # Replace hyphens/underscores with spaces
    cleaned = re.sub(r"[-_]", " ", cleaned)
    # Remove all non-alphanumeric characters
    cleaned = re.sub(r"[^a-z0-9\s]", "", cleaned)
    # Collapse multiple whitespace
    tokens = [w for w in cleaned.split() if w and w not in STOP_WORDS]
    return " ".join(tokens)

def compute_similarity(q1: str, q2: str) -> float:
    """
    Compute semantic & keyword overlap similarity between two questions.
    Returns a float between 0.0 and 1.0.
    """
    if not q1 or not q2:
        return 0.0

    raw1 = q1.strip().lower()
    raw2 = q2.strip().lower()
    if raw1 == raw2:
        return 1.0

    norm1 = normalize_text(q1)
    norm2 = normalize_text(q2)

    if norm1 == norm2 and norm1:
        return 1.0

    tokens1 = set(norm1.split())
    tokens2 = set(norm2.split())

    if not tokens1 or not tokens2:
        return 0.0

    # Jaccard similarity on content tokens
    intersection = tokens1.intersection(tokens2)
    union = tokens1.union(tokens2)
    jaccard = len(intersection) / len(union) if union else 0.0

    # Sequence Matcher ratio on normalized text
    seq_ratio = difflib.SequenceMatcher(None, norm1, norm2).ratio()

    # Combine maximum of both signals
    return max(jaccard, seq_ratio)

def is_duplicate(new_q: str, existing_questions: List[str], threshold: float = 0.65) -> bool:
    """
    Check if new_q is duplicate or semantically too close to any existing question.
    """
    if not new_q or not existing_questions:
        return False

    for existing in existing_questions:
        if compute_similarity(new_q, existing) >= threshold:
            return True

    return False
