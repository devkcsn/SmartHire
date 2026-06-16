"""
ATS Resume Scorer - Configuration
Central configuration for the Flask NLP microservice.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration."""

    # Flask
    PORT = int(os.getenv("NLP_PORT", 5001))
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10MB max upload

    # spaCy model
    SPACY_MODEL = os.getenv("SPACY_MODEL", "en_core_web_sm")

    # Scoring Weights (must sum to 1.0)
    WEIGHTS = {
        "skills": 0.40,       # 40% — Skills match (Jaccard + taxonomy)
        "tfidf": 0.25,        # 25% — TF-IDF cosine similarity
        "experience": 0.20,   # 20% — Experience match (Gaussian)
        "education": 0.10,    # 10% — Education level scoring
        "keywords": 0.05,     # 5%  — Keyword/title bonus
    }

    # Score thresholds for recommendations
    THRESHOLDS = {
        "excellent": 80,    # >= 80: "Excellent Match"
        "strong": 65,       # >= 65: "Strong Match"
        "moderate": 45,     # >= 45: "Moderate Match"
        "weak": 25,         # >= 25: "Weak Match"
        "poor": 0,          # <  25: "Poor Match"
    }

    # TF-IDF settings
    TFIDF_MAX_FEATURES = 5000
    TFIDF_NGRAM_RANGE = (1, 2)  # unigrams + bigrams
    TFIDF_SUBLINEAR_TF = True

    # Experience scoring
    EXPERIENCE_SIGMA = 2.0  # Gaussian std deviation for experience penalty

    # Education level hierarchy (higher = better)
    EDUCATION_LEVELS = {
        "phd": 100,
        "doctorate": 100,
        "masters": 85,
        "mba": 85,
        "bachelors": 70,
        "b.tech": 70,
        "b.e.": 70,
        "b.sc": 65,
        "b.a.": 60,
        "associate": 45,
        "diploma": 40,
        "high school": 25,
        "certification": 30,
    }
