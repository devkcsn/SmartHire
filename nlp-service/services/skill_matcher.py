"""
ATS Resume Scorer - Skill Matcher
Extracts skills from text by matching against the skills taxonomy.
Uses alias resolution and multi-word skill detection.
"""

import re
import logging
from models.skills_taxonomy import (
    SKILLS_DATABASE, SKILL_ALIASES, CERTIFICATION_PATTERNS,
    get_all_skills_flat, resolve_alias, get_skill_category,
)

logger = logging.getLogger(__name__)

# Pre-compute sorted skills (longest first for greedy matching)
_ALL_SKILLS = sorted(get_all_skills_flat(), key=len, reverse=True)


def extract_skills(text):
    """
    Extract skills from text by matching against the taxonomy.

    Args:
        text (str): Resume or job description text

    Returns:
        list: Unique matched skills (canonical names)
    """
    if not text:
        return []

    text_lower = text.lower()
    found_skills = set()

    # 1. Multi-word phrase matching (greedy, longest first)
    for skill in _ALL_SKILLS:
        if len(skill) < 2:
            continue
        # Use word boundary matching for short skills
        if len(skill) <= 3:
            pattern = rf'\b{re.escape(skill)}\b'
        else:
            pattern = re.escape(skill)

        if re.search(pattern, text_lower):
            canonical = resolve_alias(skill)
            found_skills.add(canonical)

    # 2. Check aliases
    for alias, canonical in SKILL_ALIASES.items():
        if len(alias) <= 2:
            pattern = rf'\b{re.escape(alias)}\b'
        else:
            pattern = re.escape(alias)
        if re.search(pattern, text_lower):
            found_skills.add(canonical)

    return sorted(found_skills)


def extract_certifications(text):
    """
    Extract certifications from text using regex patterns.

    Args:
        text (str): Resume text

    Returns:
        list: Found certifications
    """
    if not text:
        return []

    certs = []
    text_lower = text.lower()

    for pattern in CERTIFICATION_PATTERNS:
        matches = re.findall(pattern, text_lower)
        for match in matches:
            cert = match.strip().title()
            if cert and cert not in certs:
                certs.append(cert)

    return certs


def match_skills(resume_skills, job_skills):
    """
    Match resume skills against job required skills.

    Handles alias resolution so "JS" matches "JavaScript".

    Args:
        resume_skills (list): Skills from resume
        job_skills (list): Skills required by job

    Returns:
        dict: {
            "matched": list of matched skills,
            "missing": list of missing skills,
            "extra": list of extra resume skills,
            "match_ratio": float (0-1),
            "categories": dict of category breakdowns
        }
    """
    # Normalize both lists
    resume_set = {resolve_alias(s.lower().strip()) for s in resume_skills if s}
    job_set = {resolve_alias(s.lower().strip()) for s in job_skills if s}

    matched = resume_set & job_set
    missing = job_set - resume_set
    extra = resume_set - job_set

    # Category breakdown
    categories = {}
    for skill in matched:
        cat = get_skill_category(skill)
        if cat:
            categories.setdefault(cat, {"matched": [], "total": 0})
            categories[cat]["matched"].append(skill)

    for skill in job_set:
        cat = get_skill_category(skill)
        if cat:
            categories.setdefault(cat, {"matched": [], "total": 0})
            categories[cat]["total"] += 1

    match_ratio = len(matched) / len(job_set) if job_set else 0

    return {
        "matched": sorted(matched),
        "missing": sorted(missing),
        "extra": sorted(extra),
        "match_ratio": round(match_ratio, 3),
        "categories": categories,
    }
