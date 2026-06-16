"""
ATS Resume Scorer - Text Cleaner
Preprocessing and normalization utilities for resume and job description text.
"""

import re
import string


def clean_text(text):
    """
    Clean and normalize raw text extracted from PDFs.

    Steps:
        1. Normalize unicode and whitespace
        2. Remove non-printable characters
        3. Collapse multiple spaces/newlines
        4. Strip leading/trailing whitespace

    Args:
        text (str): Raw text from PDF or user input

    Returns:
        str: Cleaned text
    """
    if not text or not isinstance(text, str):
        return ""

    # Remove null bytes and non-printable characters
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)

    # Normalize various dash types to standard hyphen
    text = re.sub(r'[–—―]', '-', text)

    # Normalize various quote types
    text = re.sub(r'["""]', '"', text)
    text = re.sub(r"[''']", "'", text)

    # Collapse multiple spaces into single space
    text = re.sub(r'[ \t]+', ' ', text)

    # Collapse multiple newlines into double newline (paragraph break)
    text = re.sub(r'\n\s*\n', '\n\n', text)

    # Remove spaces before punctuation
    text = re.sub(r'\s+([.,;:!?])', r'\1', text)

    return text.strip()


def normalize_for_matching(text):
    """
    Normalize text for skill/keyword matching.
    Lowercase, remove punctuation (keep hyphens and dots for tech terms).

    Args:
        text (str): Text to normalize

    Returns:
        str: Normalized text
    """
    if not text:
        return ""

    text = text.lower().strip()

    # Keep hyphens, dots, plus signs, and hash (for C++, C#, .NET, Node.js, etc.)
    # Remove all other punctuation
    allowed = set(string.ascii_lowercase + string.digits + ' .-+#/')
    text = ''.join(c if c in allowed else ' ' for c in text)

    # Collapse multiple spaces
    text = re.sub(r'\s+', ' ', text)

    return text.strip()


def extract_sentences(text):
    """
    Split text into sentences.

    Args:
        text (str): Input text

    Returns:
        list: List of sentence strings
    """
    if not text:
        return []

    # Split on sentence-ending punctuation followed by space or newline
    sentences = re.split(r'(?<=[.!?])\s+', text)
    return [s.strip() for s in sentences if s.strip()]


def remove_stopwords_basic(text):
    """
    Remove common English stopwords without requiring NLTK download.
    Uses a built-in minimal stopword list.

    Args:
        text (str): Input text

    Returns:
        str: Text with stopwords removed
    """
    stopwords = {
        'a', 'an', 'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been',
        'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
        'could', 'should', 'may', 'might', 'shall', 'can', 'need', 'dare',
        'ought', 'used', 'i', 'me', 'my', 'myself', 'we', 'our', 'ours',
        'you', 'your', 'yours', 'he', 'him', 'his', 'she', 'her', 'hers',
        'it', 'its', 'they', 'them', 'their', 'theirs', 'what', 'which',
        'who', 'whom', 'this', 'that', 'these', 'those', 'am', 'as', 'if',
        'than', 'too', 'very', 'just', 'about', 'above', 'after', 'again',
        'against', 'all', 'also', 'any', 'because', 'before', 'below',
        'between', 'both', 'each', 'few', 'further', 'here', 'how', 'into',
        'more', 'most', 'no', 'nor', 'not', 'only', 'other', 'out', 'over',
        'own', 'same', 'so', 'some', 'such', 'then', 'there', 'through',
        'under', 'until', 'up', 'when', 'where', 'while', 'why',
    }

    words = text.lower().split()
    filtered = [w for w in words if w not in stopwords]
    return ' '.join(filtered)


def extract_years_of_experience(text):
    """
    Extract years of experience from text using regex patterns.

    Patterns matched:
        - "5 years of experience"
        - "5+ years experience"
        - "5-7 years"
        - "five years"

    Args:
        text (str): Input text

    Returns:
        float: Estimated years of experience, or 0 if not found
    """
    if not text:
        return 0

    text_lower = text.lower()

    # Number word mapping
    word_to_num = {
        'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
        'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
        'eleven': 11, 'twelve': 12, 'fifteen': 15, 'twenty': 20,
    }

    years_found = []

    # Pattern: "X+ years" or "X years" or "X-Y years"
    patterns = [
        r'(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)',
        r'(\d+)\s*-\s*(\d+)\s*(?:years?|yrs?)',
        r'(\d+)\+?\s*(?:years?|yrs?)',
        r'experience\s*(?:of\s+)?(\d+)\+?\s*(?:years?|yrs?)',
    ]

    for pattern in patterns:
        matches = re.findall(pattern, text_lower)
        for match in matches:
            if isinstance(match, tuple):
                # Range: take average
                nums = [int(x) for x in match if x.isdigit()]
                if nums:
                    years_found.append(sum(nums) / len(nums))
            else:
                years_found.append(int(match))

    # Word-based patterns
    for word, num in word_to_num.items():
        if re.search(rf'{word}\s*(?:years?|yrs?)', text_lower):
            years_found.append(num)

    if years_found:
        return max(years_found)  # Return the highest mention

    return 0
