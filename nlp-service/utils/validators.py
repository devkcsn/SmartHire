"""
ATS Resume Scorer - Input Validators
Validation helpers for API request data.
"""

import os


ALLOWED_EXTENSIONS = {'pdf'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


def validate_pdf_file(file):
    """
    Validate an uploaded PDF file.

    Checks:
        - File exists
        - Has .pdf extension
        - Is within size limits
        - Has valid PDF magic bytes

    Args:
        file: werkzeug FileStorage object

    Returns:
        tuple: (is_valid: bool, error_message: str or None)
    """
    if file is None:
        return False, "No file provided"

    if not file.filename:
        return False, "No filename"

    # Check extension
    ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
    if ext not in ALLOWED_EXTENSIONS:
        return False, f"Invalid file type '.{ext}'. Only PDF files are accepted."

    # Check file size by reading content
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)

    if size == 0:
        return False, "File is empty"

    if size > MAX_FILE_SIZE:
        return False, f"File too large ({size / (1024*1024):.1f}MB). Maximum is {MAX_FILE_SIZE / (1024*1024):.0f}MB."

    # Check PDF magic bytes
    header = file.read(5)
    file.seek(0)
    if header != b'%PDF-':
        return False, "File does not appear to be a valid PDF"

    return True, None


def validate_score_request(data):
    """
    Validate the request body for the /score-match endpoint.

    Required fields:
        - resume_data (dict): Must contain 'skills' list or 'raw_text' string
        - job_data (dict): Must contain 'description' or 'skills_required'

    Args:
        data (dict): Parsed JSON request body

    Returns:
        tuple: (is_valid: bool, error_message: str or None)
    """
    if not data:
        return False, "Request body is empty"

    if not isinstance(data, dict):
        return False, "Request body must be a JSON object"

    # Validate resume_data
    resume_data = data.get("resume_data")
    if not resume_data:
        return False, "Missing 'resume_data' in request body"

    if not isinstance(resume_data, dict):
        return False, "'resume_data' must be an object"

    has_skills = bool(resume_data.get("skills"))
    has_text = bool(resume_data.get("raw_text"))

    if not has_skills and not has_text:
        return False, "'resume_data' must contain either 'skills' (list) or 'raw_text' (string)"

    # Validate job_data
    job_data = data.get("job_data")
    if not job_data:
        return False, "Missing 'job_data' in request body"

    if not isinstance(job_data, dict):
        return False, "'job_data' must be an object"

    has_desc = bool(job_data.get("description"))
    has_required = bool(job_data.get("skills_required"))

    if not has_desc and not has_required:
        return False, "'job_data' must contain either 'description' or 'skills_required'"

    return True, None
