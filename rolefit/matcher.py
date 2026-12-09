"""Offline matching logic for RoleFit. No AI API calls."""

from __future__ import annotations

import re
from typing import Dict, List, Set

try:
    import fitz  # PyMuPDF
except ImportError:  # pragma: no cover
    fitz = None  # type: ignore

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

MAX_FILE_MB = 5
MIN_WORDS = 100

# Canonical skill -> aliases (all lower-case, matched case-insensitively)
SKILL_ALIASES: Dict[str, List[str]] = {
    "JavaScript": ["javascript", "js ", " java script"],
    "TypeScript": ["typescript"],
    "React": ["react", "react.js", "reactjs"],
    "Node.js": ["node.js", "nodejs", "node "],
    "Python": ["python"],
    "HTML": ["html"],
    "CSS": ["css"],
    "Git": ["git"],
    "GitHub": ["github"],
    "REST API": ["rest api", "restful", "api"],
    "SQL": ["sql"],
    "SQLite": ["sqlite"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MySQL": ["mysql"],
    "Flask": ["flask"],
    "FastAPI": ["fastapi"],
    "Django": ["django"],
    "Streamlit": ["streamlit"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Linux": ["linux"],
    "Windows": ["windows"],
    "Networking": ["networking", "network ", "networks"],
    "Troubleshooting": ["troubleshooting", "troubleshoot"],
    "Hardware Support": ["hardware support", "hardware"],
    "Software Installation": ["software installation", "software install", "installation"],
    "IT Support": ["it support", "technical support", "tech support"],
    "Customer Support": ["customer support", "customer service"],
    "Microsoft Excel": ["microsoft excel", "ms excel", "excel"],
    "Microsoft Word": ["microsoft word", "ms word", "word"],
    "Microsoft PowerPoint": ["microsoft powerpoint", "powerpoint", "power point"],
    "Microsoft Outlook": ["microsoft outlook", "outlook"],
    "Microsoft OneNote": ["onenote"],
    "Microsoft Access": ["microsoft access", "access "],
    "Microsoft Publisher": ["publisher"],
    "Microsoft 365": ["microsoft 365", "office 365", "microsoft office", "m365"],
    "Google Sheets": ["google sheets"],
    "Google Docs": ["google docs"],
    "Google Drive": ["google drive"],
    "Data Entry": ["data entry"],
    "Inventory Management": ["inventory management", "inventory", "stock management", "stock tracking"],
    "Communication": ["communication", "communicate"],
    "Teamwork": ["teamwork", "team work", "collaboration", "collaborate"],
    "Problem Solving": ["problem solving", "problem-solving", "problem solver"],
    "Time Management": ["time management"],
    "Attention to Detail": ["attention to detail", "detail-oriented", "detail oriented"],
    "Record Keeping": ["record keeping", "record-keeping", "documentation", "document control"],
    "Filing": ["filing"],
    "Front-End Development": ["front-end", "frontend", "front end", "front-end development"],
    "Web Development": ["web development", "web developer", "web dev"],
    "Responsive Design": ["responsive design", "responsive"],
    "UI Design": ["ui design", "user interface"],
    "Canva": ["canva"],
    "Adobe Photoshop": ["photoshop"],
    "Blender": ["blender"],
    "API Integration": ["api integration", "integrate apis"],
    "JSON": ["json"],
    "XML": ["xml"],
    "Excel Formulas": ["excel formulas", "excel formula", "vlookup", "pivot table"],
    "Data Analysis": ["data analysis", "data entry and analysis"],
    "Reporting": ["reporting", "reports"],
    "Scheduling": ["scheduling", "schedule management"],
    "Stock Tracking": ["stock tracking", "stock control"],
    "Sales Support": ["sales support", "sales skills"],
    "Cash Handling": ["cash handling", "cash handling and record"],
    "Basic Accounting": ["basic accounting", "accounting"],
    "Report Writing": ["report writing", "written reports"],
    "Presentation": ["presentation", "presentations"],
    "Research": ["research"],
    "Adaptability": ["adaptability", "adaptable", "quick learner", "fast learner"],
    "Leadership": ["leadership"],
    "Mentoring": ["mentoring", "mentoring skills"],
    "Project Management": ["project management"],
    "Critical Thinking": ["critical thinking"],
    "Creativity": ["creativity", "creative"],
    "Planning": ["planning"],
    "Organisation": ["organisation", "organization", "organisational"],
    "Office Administration": ["office administration", "office admin", "administrative"],
    "Customer Service": ["customer service"],
    "Complaint Handling": ["complaint handling", "handling complaints"],
    "Product Knowledge": ["product knowledge"],
    "POS Systems": ["pos systems", "pos system", "point of sale"],
    "Receipt Handling": ["receipt handling", "receipts"],
    "Barcode Scanning": ["barcode"],
    "Low Stock Alerts": ["low stock", "low-stock"],
    "Search and Filters": ["search", "filtering", "filters"],
    "CRUD": ["crud", "add/edit/delete", "add edit delete"],
    "Charts": ["chart", "charts", "charting", "visualisation", "visualization"],
    "Local Storage": ["local storage", "localStorage"],
    "Deployment": ["deployment", "deploy", "deployed"],
    "GitHub Pages": ["github pages"],
}

# Reverse lookup alias -> canonical
_ALIAS_TO_CANONICAL: Dict[str, str] = {}
for _canon, _aliases in SKILL_ALIASES.items():
    for _a in _aliases:
        _ALIAS_TO_CANONICAL[_a.strip().lower()] = _canon


def clean_text(text: str) -> str:
    if not text:
        return ""
    # Normalise whitespace, keep alphanumerics and basic punctuation
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def count_words(text: str) -> int:
    if not text:
        return 0
    return len([w for w in re.split(r"\s+", text.strip()) if w])


def validate_word_count(text: str, minimum: int = MIN_WORDS) -> str | None:
    """Return error message or None if OK."""
    if not text or not text.strip():
        return "Please add some text first."
    if count_words(text) < minimum:
        return f"That text is quite short ({count_words(text)} words). Please add at least {minimum} words so the match is meaningful."
    return None


def validate_file_size(size_bytes: int, max_mb: int = MAX_FILE_MB) -> str | None:
    if size_bytes > max_mb * 1024 * 1024:
        return f"File is too large ({size_bytes/1024/1024:.1f} MB). Please upload a PDF under {max_mb} MB."
    return None


def extract_skills(text: str) -> Set[str]:
    if not text:
        return set()
    low = " " + text.lower() + " "
    found: Set[str] = set()
    for alias, canonical in _ALIAS_TO_CANONICAL.items():
        # Use regex with word-ish boundaries for short aliases
        alias_esc = re.escape(alias)
        # For aliases ending with space, avoid double handling; just search substring with boundary-ish
        pattern = r"(?<!\w)" + alias_esc + r"(?!\w)"
        if re.search(pattern, low):
            found.add(canonical)
    return found


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    if fitz is None:
        raise RuntimeError("PyMuPDF (fitz) is not installed. Install requirements to read PDFs.")
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    parts: List[str] = []
    try:
        for page in doc:
            parts.append(page.get_text("text"))
    finally:
        doc.close()
    return clean_text("\n".join(parts))


def _tfidf_cosine(cv_text: str, job_text: str) -> float:
    cv = clean_text(cv_text).lower()
    job = clean_text(job_text).lower()
    if not cv or not job:
        return 0.0
    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            min_df=1,
            max_features=5000,
            lowercase=True,
        )
        matrix = vectorizer.fit_transform([cv, job])
        if matrix.shape[1] == 0:
            return 0.0
        sim = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
        return float(sim)
    except ValueError:
        return 0.0


def _calibrate(raw_cosine: float, skill_overlap: float) -> int:
    """
    Raw TF-IDF cosine typically 0.1-0.4.
    Calibrate so decent matches land 55-85, not discouraging low numbers.
    """
    calibrated_cos = min(1.0, raw_cosine * 2.0)
    combined = 0.6 * calibrated_cos + 0.4 * skill_overlap
    score = int(round(combined * 100))
    if score < 0:
        score = 0
    if score > 100:
        score = 100
    return score


def band_for_score(score: int) -> str:
    if score >= 70:
        return "Strong match"
    if score >= 40:
        return "Good potential"
    return "Early match"


def verdict_for_score(score: int, matched_count: int, missing_count: int) -> str:
    if score >= 70:
        return "Your CV lines up well with what this role asks for."
    if score >= 40:
        return "A solid base - a few gaps to close would strengthen this application."
    return "This is a stretch role for now. Focus on the missing skills below before applying."


def compute_match(cv_text: str, job_text: str) -> Dict:
    cv_text = clean_text(cv_text)
    job_text = clean_text(job_text)
    if not cv_text or not job_text:
        raise ValueError("Both CV text and job text are required.")

    cv_skills = extract_skills(cv_text)
    job_skills = extract_skills(job_text)

    matched = sorted(cv_skills & job_skills)
    missing = sorted(job_skills - cv_skills)

    if job_skills:
        skill_overlap = len(matched) / len(job_skills)
    else:
        skill_overlap = 0.0

    raw_cosine = _tfidf_cosine(cv_text, job_text)
    score = _calibrate(raw_cosine, skill_overlap)

    band = band_for_score(score)
    verdict = verdict_for_score(score, len(matched), len(missing))

    if matched:
        _n = len(matched)
        if _n == 1:
            summary = f"My CV covers 1 skill listed in the post: {matched[0]}. "
        else:
            summary = (
                f"My CV covers {_n} skills listed in the post, including "
                f"{', '.join(matched[:5])}. "
            )
    else:
        summary = "No direct skill overlap found yet. "

    if missing:
        if not matched:
            summary += (
                f"Skills worth adding: {', '.join(missing[:6])}. "
                f"Adding evidence for those would lift this score."
            )
        elif len(missing) == 1:
            summary += (
                f"The biggest gap is {missing[0]}. "
                f"Adding evidence for it in your CV would lift this score."
            )
        else:
            summary += (
                f"The biggest gaps are {', '.join(missing[:6])}. "
                f"Adding evidence for those in your CV would lift this score."
            )
    else:
        summary += "My CV covers all the listed skills."

    return {
        "score": int(score),
        "raw_cosine": round(float(raw_cosine), 4),
        "skill_overlap": round(float(skill_overlap), 3),
        "band": band,
        "verdict": verdict,
        "matched_skills": matched,
        "missing_skills": missing,
        "matched_count": len(matched),
        "missing_count": len(missing),
        "summary": summary.strip(),
        "cv_skill_count": len(cv_skills),
        "job_skill_count": len(job_skills),
    }
