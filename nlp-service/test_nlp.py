"""
SmartHire NLP Model — Python Test Backdoor
Direct access to all NLP services without the web UI.

Usage:
    python test_nlp.py                    # Run all tests with sample data
    python test_nlp.py --pdf resume.pdf   # Parse a real PDF
    python test_nlp.py --score            # Run scoring with custom data
    python test_nlp.py --interactive      # Interactive REPL mode
    python test_nlp.py --benchmark        # Performance benchmark
"""

import os
import sys
import json
import time
import argparse

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from utils.text_cleaner import clean_text, normalize_for_matching, extract_years_of_experience
from services.pdf_parser import parse_pdf_bytes
from services.ner_extractor import extract_entities
from services.skill_matcher import extract_skills, extract_certifications, match_skills
from services.tfidf_scorer import compute_match_score


# ═══════════════════════════════════════════════════
# Pretty Printing Helpers
# ═══════════════════════════════════════════════════

class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    END = '\033[0m'

def banner():
    print(f"""
{Colors.CYAN}{'═'*60}
{Colors.BOLD}  🧠 SmartHire NLP Model — Test Backdoor
{Colors.DIM}  Direct Python access to all NLP services
{Colors.CYAN}{'═'*60}{Colors.END}
""")

def section(title):
    print(f"\n{Colors.BLUE}{'─'*50}")
    print(f"  {Colors.BOLD}{title}{Colors.END}")
    print(f"{Colors.BLUE}{'─'*50}{Colors.END}")

def success(msg):
    print(f"  {Colors.GREEN}✓{Colors.END} {msg}")

def info(msg):
    print(f"  {Colors.CYAN}ℹ{Colors.END} {msg}")

def warn(msg):
    print(f"  {Colors.YELLOW}⚠{Colors.END} {msg}")

def error(msg):
    print(f"  {Colors.RED}✗{Colors.END} {msg}")

def pretty_json(data, indent=4):
    print(json.dumps(data, indent=indent, default=str))


# ═══════════════════════════════════════════════════
# Test Functions
# ═══════════════════════════════════════════════════

def test_text_cleaner():
    """Test text preprocessing utilities."""
    section("Text Cleaner")

    raw = "  John   Doe\n\n\nSoftware   Engineer\n  Skills:  Python,  React  "
    cleaned = clean_text(raw)
    success(f"clean_text: '{cleaned}'")

    normalized = normalize_for_matching("React.js / Node.JS / C++")
    success(f"normalize: '{normalized}'")

    years = extract_years_of_experience("I have 5+ years of experience in web development")
    success(f"extract_years: {years} years")

    years2 = extract_years_of_experience("Worked at Google from 2018 to 2023")
    success(f"extract_years (date range): {years2} years")


def test_skill_extraction():
    """Test skill extraction from text."""
    section("Skill Extraction")

    text = """
    Senior Full-Stack Developer with expertise in Python, JavaScript, React.js, 
    Node.js, MongoDB, PostgreSQL, Docker, Kubernetes, and AWS. 
    Experience with CI/CD pipelines, GraphQL, and microservices architecture.
    Proficient in TypeScript, Next.js, and TailwindCSS.
    """

    skills = extract_skills(text)
    success(f"Found {len(skills)} skills:")
    for i, skill in enumerate(skills):
        print(f"    {Colors.DIM}{i+1:2d}.{Colors.END} {skill}")

    certs = extract_certifications("AWS Certified Solutions Architect, PMP, Certified Kubernetes Administrator")
    success(f"Found {len(certs)} certifications: {certs}")


def test_skill_matching():
    """Test skill matching between resume and job."""
    section("Skill Matching")

    resume_skills = ["python", "react", "node.js", "mongodb", "docker", "aws", "javascript", "express"]
    job_skills = ["react", "node.js", "python", "typescript", "kubernetes", "aws", "mongodb", "docker", "graphql"]

    result = match_skills(resume_skills, job_skills)

    success(f"Match ratio: {result['match_ratio']:.1%}")
    print(f"    {Colors.GREEN}Matched:{Colors.END} {', '.join(result['matched'])}")
    print(f"    {Colors.RED}Missing:{Colors.END} {', '.join(result['missing'])}")
    print(f"    {Colors.YELLOW}Extra:{Colors.END}   {', '.join(result['extra'])}")


def test_ner_extraction():
    """Test Named Entity Recognition."""
    section("NER Extraction")

    text = """
    John Doe
    john.doe@gmail.com | +1-555-0123
    linkedin.com/in/johndoe | github.com/johndoe

    Senior Software Engineer with 7 years of experience in full-stack development.
    
    Education:
    B.Tech in Computer Science from MIT, 2016
    
    Experience:
    Senior Developer at Google (2020 - Present)
    Software Engineer at Amazon (2016 - 2020)
    """

    entities = extract_entities(text)

    for key, value in entities.items():
        if value:
            success(f"{key}: {value}")
        else:
            warn(f"{key}: (not detected)")


def test_scoring():
    """Test the full TF-IDF scoring pipeline."""
    section("TF-IDF Scoring")

    resume_data = {
        "skills": ["python", "react", "node.js", "mongodb", "javascript", "express", "docker", "aws"],
        "experience_years": 5,
        "education": [{"degree": "bachelors", "field": "Computer Science"}],
        "raw_text": """Experienced full-stack developer with 5 years building scalable web applications.
        Expert in React, Node.js, Python, MongoDB. Deployed containerized microservices on AWS using Docker.
        Led a team of 4 engineers. Built REST APIs serving 10K+ requests/day. Implemented CI/CD pipelines.""",
    }

    job_data = {
        "title": "Senior Full-Stack Developer",
        "description": """We are looking for a senior full-stack developer with deep expertise in React, 
        Node.js, Python, and cloud technologies. Must have 3+ years experience with modern web frameworks, 
        RESTful APIs, databases, and CI/CD pipelines. Knowledge of TypeScript, Kubernetes, and GraphQL is a plus.
        You will lead a small team and architect scalable solutions.""",
        "skills_required": ["react", "node.js", "python", "typescript", "kubernetes", "aws", "mongodb", "docker"],
        "experience_required": 3,
        "education_required": "bachelors",
    }

    start = time.time()
    result = compute_match_score(resume_data, job_data)
    elapsed = time.time() - start

    # Display results
    score = result["match_score"]
    rec = result["recommendation"]

    # Color based on score
    if score >= 80:
        color = Colors.GREEN
    elif score >= 65:
        color = Colors.CYAN
    elif score >= 45:
        color = Colors.YELLOW
    else:
        color = Colors.RED

    print(f"""
    {Colors.BOLD}╔══════════════════════════════════╗
    ║  ATS SCORE: {color}{score:>5.1f}/100{Colors.END}{Colors.BOLD}           ║
    ║  {rec:<32s}║
    ╚══════════════════════════════════╝{Colors.END}
    """)

    print(f"  {Colors.BOLD}Breakdown:{Colors.END}")
    bd = result["breakdown"]
    bars = {
        "Skills (40%)":     bd["skills_score"],
        "TF-IDF (25%)":     bd["tfidf_score"],
        "Experience (20%)": bd["experience_score"],
        "Education (10%)":  bd["education_score"],
        "Keywords (5%)":    bd["keyword_score"],
    }

    for label, val in bars.items():
        bar_len = int(val / 100 * 30)
        bar = '█' * bar_len + '░' * (30 - bar_len)
        print(f"    {label:<18s} {bar} {val:5.1f}")

    print(f"\n  {Colors.GREEN}Matched:{Colors.END} {', '.join(result['matched_skills'])}")
    print(f"  {Colors.RED}Missing:{Colors.END} {', '.join(result['missing_skills'])}")
    print(f"  {Colors.DIM}Time: {elapsed*1000:.1f}ms{Colors.END}")

    return result


def test_pdf_parse(filepath):
    """Parse a real PDF file."""
    section(f"PDF Parsing: {os.path.basename(filepath)}")

    if not os.path.exists(filepath):
        error(f"File not found: {filepath}")
        return None

    with open(filepath, 'rb') as f:
        pdf_bytes = f.read()

    info(f"File size: {len(pdf_bytes) / 1024:.1f} KB")

    start = time.time()
    result = parse_pdf_bytes(pdf_bytes)
    parse_time = time.time() - start

    if not result["raw_text"]:
        error("Could not extract text from PDF")
        return None

    success(f"Extracted {len(result['raw_text'])} chars from {result['pages']} pages ({result['extraction_method']})")
    success(f"Sections found: {list(result['sections'].keys())}")
    info(f"Parse time: {parse_time*1000:.1f}ms")

    # Run NER
    raw_text = clean_text(result["raw_text"])
    entities = extract_entities(raw_text, result.get("sections"))
    skills = extract_skills(raw_text)
    certs = extract_certifications(raw_text)
    entities["skills"] = skills
    entities["certifications"] = certs

    section("Extracted Profile")
    for key, value in entities.items():
        if value:
            if isinstance(value, list) and len(value) > 5:
                success(f"{key}: {value[:5]} ... ({len(value)} total)")
            else:
                success(f"{key}: {value}")

    return {**entities, "raw_text": raw_text}


def test_full_pipeline(pdf_path, job_desc, job_title="", exp_req=0, edu_req=""):
    """Run the full pipeline: PDF → Parse → NER → Score."""
    section("Full Pipeline Test")

    # Parse PDF
    resume_data = test_pdf_parse(pdf_path)
    if not resume_data:
        return

    # Build job data
    job_data = {
        "title": job_title,
        "description": job_desc,
        "skills_required": extract_skills(job_desc),
        "experience_required": exp_req,
        "education_required": edu_req,
    }

    info(f"Job skills detected: {job_data['skills_required']}")

    # Score
    section("Scoring Result")
    start = time.time()
    result = compute_match_score(resume_data, job_data)
    elapsed = time.time() - start

    score = result["match_score"]
    if score >= 80:
        color = Colors.GREEN
    elif score >= 65:
        color = Colors.CYAN
    elif score >= 45:
        color = Colors.YELLOW
    else:
        color = Colors.RED

    print(f"\n    {Colors.BOLD}Score: {color}{score:.1f}/100{Colors.END} — {result['recommendation']}")
    print(f"    {Colors.DIM}Scored in {elapsed*1000:.1f}ms{Colors.END}\n")

    return result


def interactive_mode():
    """Interactive REPL for testing NLP components."""
    section("Interactive Mode")
    print(f"""
  Commands:
    {Colors.BOLD}skills <text>{Colors.END}    — Extract skills from text
    {Colors.BOLD}match <r> | <j>{Colors.END}  — Match resume skills vs job skills (comma-separated)
    {Colors.BOLD}ner <text>{Colors.END}       — Run NER on text
    {Colors.BOLD}score{Colors.END}            — Score with prompted inputs
    {Colors.BOLD}pdf <path>{Colors.END}       — Parse a PDF file
    {Colors.BOLD}clean <text>{Colors.END}     — Clean/normalize text
    {Colors.BOLD}quit{Colors.END}             — Exit
    """)

    while True:
        try:
            raw = input(f"{Colors.CYAN}smarthire>{Colors.END} ").strip()
            if not raw:
                continue

            parts = raw.split(maxsplit=1)
            cmd = parts[0].lower()
            arg = parts[1] if len(parts) > 1 else ""

            if cmd in ('quit', 'exit', 'q'):
                print("Bye! 👋")
                break

            elif cmd == 'skills':
                if not arg:
                    arg = input("  Enter text: ")
                skills = extract_skills(arg)
                success(f"Found {len(skills)} skills: {skills}")

            elif cmd == 'match':
                if '|' in arg:
                    r_part, j_part = arg.split('|', 1)
                else:
                    r_part = arg or input("  Resume skills (comma-sep): ")
                    j_part = input("  Job skills (comma-sep): ")
                r_skills = [s.strip() for s in r_part.split(',') if s.strip()]
                j_skills = [s.strip() for s in j_part.split(',') if s.strip()]
                result = match_skills(r_skills, j_skills)
                success(f"Ratio: {result['match_ratio']:.1%}")
                print(f"    Matched: {result['matched']}")
                print(f"    Missing: {result['missing']}")

            elif cmd == 'ner':
                if not arg:
                    arg = input("  Enter text: ")
                entities = extract_entities(arg)
                for k, v in entities.items():
                    if v:
                        success(f"{k}: {v}")

            elif cmd == 'score':
                print("  Enter resume text (end with empty line):")
                lines = []
                while True:
                    line = input("  ")
                    if not line:
                        break
                    lines.append(line)
                resume_text = '\n'.join(lines)

                print("  Enter job description (end with empty line):")
                jlines = []
                while True:
                    line = input("  ")
                    if not line:
                        break
                    jlines.append(line)
                job_text = '\n'.join(jlines)

                resume_data = {"raw_text": resume_text, "skills": extract_skills(resume_text), "experience_years": 0, "education": []}
                job_data = {"title": "", "description": job_text, "skills_required": extract_skills(job_text), "experience_required": 0}
                result = compute_match_score(resume_data, job_data)
                print(f"\n    Score: {result['match_score']}/100 — {result['recommendation']}")

            elif cmd == 'pdf':
                if not arg:
                    arg = input("  PDF path: ")
                test_pdf_parse(arg)

            elif cmd == 'clean':
                if not arg:
                    arg = input("  Enter text: ")
                print(f"  Cleaned: {clean_text(arg)}")
                print(f"  Normalized: {normalize_for_matching(arg)}")

            else:
                warn(f"Unknown command: {cmd}")

        except KeyboardInterrupt:
            print("\nBye! 👋")
            break
        except Exception as e:
            error(f"{e}")


def benchmark():
    """Run performance benchmark."""
    section("Performance Benchmark")

    resume_data = {
        "skills": ["python", "react", "node.js", "mongodb", "docker", "aws"],
        "experience_years": 5,
        "education": [{"degree": "bachelors", "field": "Computer Science"}],
        "raw_text": "Full-stack developer expert in Python React Node.js MongoDB Docker AWS " * 20,
    }

    job_data = {
        "title": "Senior Developer",
        "description": "Looking for developer with React Node.js Python TypeScript Kubernetes AWS " * 10,
        "skills_required": ["react", "node.js", "python", "typescript", "kubernetes", "aws"],
        "experience_required": 3,
    }

    iterations = 100
    times = []

    for i in range(iterations):
        start = time.time()
        compute_match_score(resume_data, job_data)
        times.append(time.time() - start)

    avg = sum(times) / len(times) * 1000
    mn = min(times) * 1000
    mx = max(times) * 1000

    success(f"Iterations: {iterations}")
    success(f"Average: {avg:.2f}ms")
    success(f"Min: {mn:.2f}ms | Max: {mx:.2f}ms")
    success(f"Throughput: {1000/avg:.0f} scores/sec")


# ═══════════════════════════════════════════════════
# Main Entry Point
# ═══════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="SmartHire NLP Model — Test Backdoor")
    parser.add_argument('--pdf', type=str, help='Path to a PDF resume to parse')
    parser.add_argument('--job', type=str, help='Job description text (used with --pdf for full pipeline)')
    parser.add_argument('--score', action='store_true', help='Run scoring test with sample data')
    parser.add_argument('--interactive', '-i', action='store_true', help='Interactive REPL mode')
    parser.add_argument('--benchmark', '-b', action='store_true', help='Performance benchmark')
    parser.add_argument('--all', '-a', action='store_true', help='Run all tests')

    args = parser.parse_args()

    banner()

    if args.interactive:
        interactive_mode()
        return

    if args.benchmark:
        benchmark()
        return

    if args.pdf:
        if args.job:
            test_full_pipeline(args.pdf, args.job)
        else:
            test_pdf_parse(args.pdf)
        return

    if args.score or args.all or len(sys.argv) == 1:
        # Run all tests by default
        test_text_cleaner()
        test_skill_extraction()
        test_skill_matching()
        test_ner_extraction()
        result = test_scoring()

        section("Summary")
        success("All NLP components tested successfully")
        info("Use --interactive for REPL mode")
        info("Use --pdf <file> to parse a real resume")
        info("Use --benchmark for performance testing")


if __name__ == '__main__':
    main()
