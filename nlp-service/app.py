"""
SmartHire - Flask NLP Application
AI microservice for resume parsing, NER extraction, and job-candidate matching.

Endpoints:
    POST /parse-pdf     - Parse a resume PDF and extract structured data
    POST /score-match   - Score match between resume and job description
    GET  /health        - Health check endpoint
"""

import os
import sys
import time
import logging
from flask import Flask, request, jsonify
from flask_cors import CORS

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from utils.validators import validate_pdf_file, validate_score_request
from utils.text_cleaner import clean_text
from services.pdf_parser import parse_pdf_bytes
from services.ner_extractor import extract_entities
from services.skill_matcher import extract_skills, extract_certifications
from services.tfidf_scorer import compute_match_score

# ─────────────────────────────────────────────────
# Flask App Setup
# ─────────────────────────────────────────────────

app = Flask(__name__)
CORS(app)
app.config['MAX_CONTENT_LENGTH'] = Config.MAX_CONTENT_LENGTH

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger("ats-scorer")


# ─────────────────────────────────────────────────
# API Endpoints
# ─────────────────────────────────────────────────

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "SmartHire - NLP Service",
        "version": "1.0.0",
        "components": {
            "pdf_parser": "ready",
            "ner_engine": "ready",
            "tfidf_scorer": "ready",
            "skill_matcher": "ready",
        }
    })


@app.route('/parse-pdf', methods=['POST'])
def parse_pdf():
    """
    Parse a resume PDF and extract structured data.

    Request: multipart/form-data with 'file' field (PDF)
    Response: Parsed resume data with NER entities
    """
    start_time = time.time()

    try:
        # Validate file
        if 'file' not in request.files:
            return jsonify({"success": False, "error": "No file provided. Use 'file' field."}), 400

        file = request.files['file']
        is_valid, error = validate_pdf_file(file)
        if not is_valid:
            return jsonify({"success": False, "error": error}), 400

        # Read PDF bytes
        pdf_bytes = file.read()

        # Parse PDF
        pdf_result = parse_pdf_bytes(pdf_bytes)
        if not pdf_result["raw_text"]:
            return jsonify({
                "success": False,
                "error": "Could not extract text from PDF. The file may be image-based or corrupted."
            }), 422

        # Clean text
        raw_text = clean_text(pdf_result["raw_text"])

        # NER extraction
        entities = extract_entities(raw_text, pdf_result.get("sections"))

        # Skill extraction
        skills = extract_skills(raw_text)
        entities["skills"] = skills

        # Certification extraction
        certs = extract_certifications(raw_text)
        entities["certifications"] = certs

        elapsed = round(time.time() - start_time, 3)
        logger.info(f"PDF parsed in {elapsed}s: {len(raw_text)} chars, {len(skills)} skills")

        return jsonify({
            "success": True,
            "data": {
                **entities,
                "raw_text": raw_text,
                "pages": pdf_result["pages"],
                "sections": list(pdf_result["sections"].keys()),
                "extraction_method": pdf_result["extraction_method"],
            },
            "processing_time": elapsed,
        })

    except Exception as e:
        logger.error(f"PDF parsing failed: {e}", exc_info=True)
        return jsonify({"success": False, "error": f"Internal error: {str(e)}"}), 500


@app.route('/score-match', methods=['POST'])
def score_match():
    """
    Score match between resume data and job data.

    Request JSON:
    {
        "resume_data": {"skills": [...], "experience_years": 5, "raw_text": "..."},
        "job_data": {"title": "...", "description": "...", "skills_required": [...]}
    }
    """
    start_time = time.time()

    try:
        data = request.get_json(silent=True)

        # Validate
        is_valid, error = validate_score_request(data)
        if not is_valid:
            return jsonify({"success": False, "error": error}), 400

        resume_data = data["resume_data"]
        job_data = data["job_data"]

        # Compute score
        result = compute_match_score(resume_data, job_data)

        elapsed = round(time.time() - start_time, 3)
        logger.info(f"Score computed in {elapsed}s: {result['match_score']}/100 ({result['recommendation']})")

        return jsonify({
            "success": True,
            "data": result,
            "processing_time": elapsed,
        })

    except Exception as e:
        logger.error(f"Scoring failed: {e}", exc_info=True)
        return jsonify({"success": False, "error": f"Internal error: {str(e)}"}), 500


# ─────────────────────────────────────────────────
# Run
# ─────────────────────────────────────────────────

if __name__ == '__main__':
    port = Config.PORT
    logger.info(f"Starting SmartHire NLP Service on port {port}")
    logger.info(f"Scoring weights: {Config.WEIGHTS}")
    app.run(host='0.0.0.0', port=port, debug=Config.DEBUG)
