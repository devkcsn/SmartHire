"""
ATS Resume Scorer - PDF Parser
Dual-engine PDF text extraction using PyMuPDF (primary) and pdfplumber (fallback).
"""

import re
import logging

logger = logging.getLogger(__name__)

SECTION_PATTERNS = {
    "contact": r'(?i)^[\s]*(?:contact\s*(?:info(?:rmation)?)?|personal\s*(?:info|details?))',
    "summary": r'(?i)^[\s]*(?:summary|objective|about\s*me|professional\s*summary|profile)',
    "experience": r'(?i)^[\s]*(?:(?:work\s*|professional\s*)?experience|work\s*history|employment)',
    "education": r'(?i)^[\s]*(?:education(?:al)?|academic)',
    "skills": r'(?i)^[\s]*(?:(?:technical\s*|core\s*)?skills|competencies|expertise|technologies)',
    "projects": r'(?i)^[\s]*(?:projects?|portfolio)',
    "certifications": r'(?i)^[\s]*(?:certifications?|licenses?|credentials)',
    "achievements": r'(?i)^[\s]*(?:achievements?|awards?|honors?)',
}


def parse_pdf_bytes(pdf_bytes):
    result = {"raw_text": "", "pages": 0, "sections": {}, "extraction_method": "none"}

    text, pages = _extract_with_pymupdf(pdf_bytes)
    if text and len(text.strip()) > 50:
        result.update({"raw_text": text, "pages": pages, "extraction_method": "pymupdf"})
    else:
        text, pages = _extract_with_pdfplumber(pdf_bytes)
        if text:
            result.update({"raw_text": text, "pages": pages, "extraction_method": "pdfplumber"})
        else:
            return result

    result["sections"] = _detect_sections(result["raw_text"])
    return result


def _extract_with_pymupdf(pdf_bytes):
    try:
        import fitz
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        pages = doc.page_count
        text_parts = [doc[i].get_text("text") for i in range(pages)]
        doc.close()
        return '\n\n'.join([t for t in text_parts if t]), pages
    except Exception as e:
        logger.error(f"PyMuPDF failed: {e}")
        return "", 0


def _extract_with_pdfplumber(pdf_bytes):
    try:
        import pdfplumber, io
        pdf = pdfplumber.open(io.BytesIO(pdf_bytes))
        pages = len(pdf.pages)
        text_parts = [p.extract_text() or "" for p in pdf.pages]
        pdf.close()
        return '\n\n'.join([t for t in text_parts if t]), pages
    except Exception as e:
        logger.error(f"pdfplumber failed: {e}")
        return "", 0


def _detect_sections(text):
    if not text:
        return {}
    sections = {}
    lines = text.split('\n')
    current_section = "header"
    current_content = []

    for line in lines:
        matched = None
        for name, pattern in SECTION_PATTERNS.items():
            if re.match(pattern, line.strip()):
                matched = name
                break
        if matched:
            if current_content:
                content = '\n'.join(current_content).strip()
                if content:
                    sections[current_section] = content
            current_section = matched
            current_content = []
        else:
            current_content.append(line)

    if current_content:
        content = '\n'.join(current_content).strip()
        if content:
            sections[current_section] = content
    return sections
