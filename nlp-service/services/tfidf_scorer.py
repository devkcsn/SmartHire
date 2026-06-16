"""
ATS Resume Scorer - TF-IDF Scoring Engine
Multi-factor scoring: TF-IDF cosine similarity, skills matching,
experience matching, education scoring, and keyword bonuses.
"""

import re
import math
import logging
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from config import Config
from utils.text_cleaner import normalize_for_matching, remove_stopwords_basic
from services.skill_matcher import extract_skills, match_skills

logger = logging.getLogger(__name__)


def compute_match_score(resume_data, job_data):
    """
    Compute a multi-factor ATS match score.

    Args:
        resume_data (dict): {skills, experience_years, education, raw_text, ...}
        job_data (dict): {title, description, skills_required, experience_required, ...}

    Returns:
        dict: {match_score, breakdown, matched_skills, missing_skills, recommendation, ...}
    """
    weights = Config.WEIGHTS

    # 1. Skills Score (40%)
    skills_result = _compute_skills_score(resume_data, job_data)

    # 2. TF-IDF Cosine Similarity (25%)
    tfidf_score = _compute_tfidf_score(resume_data, job_data)

    # 3. Experience Score (20%)
    exp_score = _compute_experience_score(resume_data, job_data)

    # 4. Education Score (10%)
    edu_score = _compute_education_score(resume_data, job_data)

    # 5. Keyword Bonus (5%)
    keyword_score = _compute_keyword_score(resume_data, job_data)

    # Weighted final score
    final_score = (
        skills_result["score"] * weights["skills"] +
        tfidf_score * weights["tfidf"] +
        exp_score * weights["experience"] +
        edu_score * weights["education"] +
        keyword_score * weights["keywords"]
    )

    final_score = round(min(100, max(0, final_score)), 1)

    # Recommendation
    recommendation = _get_recommendation(final_score)

    return {
        "match_score": final_score,
        "breakdown": {
            "skills_score": round(skills_result["score"], 1),
            "tfidf_score": round(tfidf_score, 1),
            "experience_score": round(exp_score, 1),
            "education_score": round(edu_score, 1),
            "keyword_score": round(keyword_score, 1),
        },
        "matched_skills": skills_result["matched"],
        "missing_skills": skills_result["missing"],
        "extra_skills": skills_result.get("extra", []),
        "skill_match_ratio": skills_result.get("ratio", 0),
        "recommendation": recommendation,
        "weights_used": weights,
    }


def _compute_skills_score(resume_data, job_data):
    """Compute skills match score using Jaccard + taxonomy matching."""
    resume_skills = resume_data.get("skills", [])
    job_skills = job_data.get("skills_required", [])

    # If no job skills specified, extract from description
    if not job_skills and job_data.get("description"):
        job_skills = extract_skills(job_data["description"])

    # If no resume skills specified, extract from raw_text
    if not resume_skills and resume_data.get("raw_text"):
        resume_skills = extract_skills(resume_data["raw_text"])

    if not job_skills:
        return {"score": 50, "matched": resume_skills[:10], "missing": [], "extra": [], "ratio": 0.5}

    result = match_skills(resume_skills, job_skills)

    # Score: weighted ratio (0-100)
    score = result["match_ratio"] * 100

    # Bonus for having extra relevant skills (up to 10 points)
    extra_bonus = min(10, len(result["extra"]) * 1.5)
    score = min(100, score + extra_bonus)

    return {
        "score": score,
        "matched": result["matched"],
        "missing": result["missing"],
        "extra": result["extra"],
        "ratio": result["match_ratio"],
    }


def _compute_tfidf_score(resume_data, job_data):
    """Compute TF-IDF cosine similarity between resume and job description."""
    resume_text = resume_data.get("raw_text", "")
    job_text = job_data.get("description", "")

    if not resume_text or not job_text:
        return 50.0  # Neutral score if text missing

    # Preprocess
    resume_clean = remove_stopwords_basic(normalize_for_matching(resume_text))
    job_clean = remove_stopwords_basic(normalize_for_matching(job_text))

    if not resume_clean or not job_clean:
        return 50.0

    try:
        vectorizer = TfidfVectorizer(
            max_features=Config.TFIDF_MAX_FEATURES,
            ngram_range=Config.TFIDF_NGRAM_RANGE,
            sublinear_tf=Config.TFIDF_SUBLINEAR_TF,
            stop_words='english',
        )

        tfidf_matrix = vectorizer.fit_transform([resume_clean, job_clean])
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]

        # Scale to 0-100 (cosine similarity is 0-1, but typical range is 0.05-0.5)
        score = min(100, similarity * 200)

        return score

    except Exception as e:
        logger.error(f"TF-IDF computation failed: {e}")
        return 50.0


def _compute_experience_score(resume_data, job_data):
    """
    Score experience match using Gaussian penalty.
    Perfect match = 100, penalty increases with distance from required.
    """
    resume_exp = resume_data.get("experience_years", 0)
    required_exp = job_data.get("experience_required", 0)

    if required_exp == 0:
        # No requirement specified — give bonus for having experience
        return min(100, 60 + resume_exp * 5)

    if resume_exp == 0 and required_exp > 0:
        return 20.0  # Has requirement but no detected experience

    # Gaussian penalty: score = 100 * exp(-(diff^2) / (2 * sigma^2))
    diff = resume_exp - required_exp
    sigma = Config.EXPERIENCE_SIGMA

    score = 100 * math.exp(-(diff ** 2) / (2 * sigma ** 2))

    # Bonus for exceeding (up to a point)
    if diff > 0:
        score = min(100, score + diff * 3)

    return max(0, min(100, score))


def _compute_education_score(resume_data, job_data):
    """Score education level against job requirements."""
    education = resume_data.get("education", [])
    required_edu = job_data.get("education_required", "").lower()

    levels = Config.EDUCATION_LEVELS

    if not education:
        return 30.0 if not required_edu else 15.0

    # Get highest education level from resume
    resume_level = 0
    for edu in education:
        degree = edu.get("degree", "").lower()
        level = levels.get(degree, 0)
        resume_level = max(resume_level, level)

    if not required_edu:
        # No requirement — just having education is good
        return min(100, resume_level + 10)

    required_level = levels.get(required_edu, 50)

    if resume_level >= required_level:
        return 100.0
    elif resume_level >= required_level * 0.7:
        return 70.0
    else:
        return max(20, (resume_level / required_level) * 100) if required_level > 0 else 50.0


def _compute_keyword_score(resume_data, job_data):
    """Score based on job title and role keyword matches."""
    resume_text = (resume_data.get("raw_text", "") or "").lower()
    job_title = (job_data.get("title", "") or "").lower()
    job_desc = (job_data.get("description", "") or "").lower()

    if not resume_text:
        return 30.0

    score = 50.0  # Base score

    # Check if job title appears in resume
    if job_title and job_title in resume_text:
        score += 30

    # Check for individual title words
    if job_title:
        title_words = [w for w in job_title.split() if len(w) > 3]
        if title_words:
            matched_words = sum(1 for w in title_words if w in resume_text)
            score += (matched_words / len(title_words)) * 20

    return min(100, score)


def _get_recommendation(score):
    """Get recommendation label based on score."""
    thresholds = Config.THRESHOLDS
    if score >= thresholds["excellent"]:
        return "Excellent Match"
    elif score >= thresholds["strong"]:
        return "Strong Match"
    elif score >= thresholds["moderate"]:
        return "Moderate Match"
    elif score >= thresholds["weak"]:
        return "Weak Match"
    else:
        return "Poor Match"
