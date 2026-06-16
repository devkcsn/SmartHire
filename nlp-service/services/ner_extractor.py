"""
ATS Resume Scorer - NER Extractor
Uses spaCy + custom regex patterns to extract structured data from resume text.
"""

import re
import logging

logger = logging.getLogger(__name__)

# Lazy-load spaCy model
_nlp = None

def _get_nlp():
    global _nlp
    if _nlp is None:
        try:
            import spacy
            _nlp = spacy.load("en_core_web_sm")
            logger.info("spaCy model loaded successfully")
        except Exception as e:
            logger.warning(f"spaCy model not available: {e}")
            _nlp = False
    return _nlp if _nlp else None


# Regex patterns
EMAIL_PATTERN = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+')
PHONE_PATTERN = re.compile(r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}')
LINKEDIN_PATTERN = re.compile(r'(?:https?://)?(?:www\.)?linkedin\.com/in/[\w-]+/?')
GITHUB_PATTERN = re.compile(r'(?:https?://)?(?:www\.)?github\.com/[\w-]+/?')
URL_PATTERN = re.compile(r'https?://[\w.-]+(?:/[\w./-]*)?')

EXPERIENCE_PATTERNS = [
    re.compile(r'(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)', re.I),
    re.compile(r'(\d+)\s*-\s*(\d+)\s*(?:years?|yrs?)', re.I),
    re.compile(r'experience\s*(?:of\s+)?(\d+)\+?\s*(?:years?|yrs?)', re.I),
]

DEGREE_KEYWORDS = {
    'phd': ['ph.d', 'phd', 'doctorate', 'doctor of philosophy'],
    'masters': ['m.s.', 'ms', 'm.sc', 'msc', 'm.tech', 'mtech', 'm.a.', 'ma', 'master'],
    'mba': ['mba', 'm.b.a'],
    'bachelors': ['b.s.', 'bs', 'b.sc', 'bsc', 'b.tech', 'btech', 'b.e.', 'be', 'b.a.', 'ba', 'bachelor'],
    'associate': ['associate'],
    'diploma': ['diploma', 'certificate'],
}


def extract_entities(text, sections=None):
    """
    Extract structured entities from resume text.

    Returns:
        dict with keys: name, email, phone, skills, experience_years,
                       education, certifications, links, summary
    """
    if not text:
        return _empty_result()

    result = _empty_result()

    # Extract contact info
    result["email"] = _extract_email(text)
    result["phone"] = _extract_phone(text)
    result["links"] = _extract_links(text)

    # Extract name using spaCy NER
    result["name"] = _extract_name(text)

    # Extract experience years
    result["experience_years"] = _extract_experience_years(text)

    # Extract education
    result["education"] = _extract_education(text, sections)

    # Extract summary from sections
    if sections and "summary" in sections:
        result["summary"] = sections["summary"][:500]
    else:
        # Use first 200 chars as summary
        result["summary"] = text[:200].strip()

    return result


def _empty_result():
    return {
        "name": "",
        "email": "",
        "phone": "",
        "skills": [],
        "experience_years": 0,
        "education": [],
        "certifications": [],
        "links": {},
        "summary": "",
    }


def _extract_email(text):
    match = EMAIL_PATTERN.search(text)
    return match.group(0) if match else ""


def _extract_phone(text):
    match = PHONE_PATTERN.search(text)
    if match:
        phone = match.group(0).strip()
        digits = re.sub(r'\D', '', phone)
        if 7 <= len(digits) <= 15:
            return phone
    return ""


def _extract_links(text):
    links = {}
    linkedin = LINKEDIN_PATTERN.search(text)
    if linkedin:
        links["linkedin"] = linkedin.group(0)
    github = GITHUB_PATTERN.search(text)
    if github:
        links["github"] = github.group(0)
    # Other URLs
    urls = URL_PATTERN.findall(text)
    portfolio_urls = [u for u in urls if 'linkedin.com' not in u and 'github.com' not in u]
    if portfolio_urls:
        links["portfolio"] = portfolio_urls[0]
    return links


def _extract_name(text):
    nlp = _get_nlp()
    if nlp:
        # Process only first 500 chars for name detection
        doc = nlp(text[:500])
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                name = ent.text.strip()
                # Validate: should be 2-4 words, no digits
                words = name.split()
                if 1 <= len(words) <= 4 and not any(c.isdigit() for c in name):
                    return name

    # Fallback: first line might be the name
    first_line = text.strip().split('\n')[0].strip()
    words = first_line.split()
    if 1 <= len(words) <= 4 and not any(c.isdigit() for c in first_line):
        if not EMAIL_PATTERN.search(first_line) and not PHONE_PATTERN.search(first_line):
            return first_line
    return ""


def _extract_experience_years(text):
    years = []
    for pattern in EXPERIENCE_PATTERNS:
        matches = pattern.findall(text)
        for m in matches:
            if isinstance(m, tuple):
                nums = [int(x) for x in m if x.isdigit()]
                if nums:
                    years.append(max(nums))
            else:
                years.append(int(m))

    # Also try to detect from date ranges (e.g., "2018 - 2023")
    date_ranges = re.findall(r'(20\d{2})\s*[-–]\s*(20\d{2}|present|current)', text, re.I)
    import datetime
    current_year = datetime.datetime.now().year
    for start, end in date_ranges:
        start_yr = int(start)
        end_yr = current_year if end.lower() in ('present', 'current') else int(end)
        diff = end_yr - start_yr
        if 0 < diff < 50:
            years.append(diff)

    return max(years) if years else 0


def _extract_education(text, sections=None):
    edu_text = text
    if sections and "education" in sections:
        edu_text = sections["education"]

    education = []
    edu_lower = edu_text.lower()

    for degree_level, keywords in DEGREE_KEYWORDS.items():
        for kw in keywords:
            if kw in edu_lower:
                # Try to extract field of study
                field = _extract_field_of_study(edu_text, kw)
                education.append({
                    "degree": degree_level,
                    "field": field,
                })
                break  # Don't double-count same level

    return education


def _extract_field_of_study(text, degree_keyword):
    """Try to find the field of study near a degree keyword."""
    fields = [
        "computer science", "computer engineering", "software engineering",
        "information technology", "electrical engineering", "mechanical engineering",
        "civil engineering", "data science", "mathematics", "statistics",
        "physics", "chemistry", "biology", "business administration",
        "economics", "finance", "marketing", "management",
        "artificial intelligence", "machine learning",
        "information systems", "cybersecurity",
    ]

    text_lower = text.lower()
    for field in fields:
        if field in text_lower:
            return field.title()

    # Pattern: "in <field>"
    pattern = re.compile(rf'{re.escape(degree_keyword)}\s+(?:in|of)\s+([\w\s]+?)(?:\n|,|\.|from|\d)', re.I)
    match = pattern.search(text)
    if match:
        field = match.group(1).strip()
        if 2 <= len(field.split()) <= 5:
            return field.title()

    return ""
