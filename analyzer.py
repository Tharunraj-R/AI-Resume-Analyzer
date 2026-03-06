import re
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from skills import skills_list, roles


def extract_skills(text: str) -> tuple[list[str], list[str]]:
    """Return a tuple of (found_skills, missing_skills).

    Matching is done on word boundaries to avoid partial matches
    (e.g. "java" shouldn't match inside "javascript").
    """

    text = text.lower()
    found: list[str] = []
    missing: list[str] = []

    for skill in skills_list:
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"
        if re.search(pattern, text):
            found.append(skill)
        else:
            missing.append(skill)

    return found, missing


def calculate_ats_score(text, found_skills):

    score = 0

    # basic points per matched skill
    score += len(found_skills) * 5

    # longer resumes sometimes score better in ATS
    if len(text.split()) > 300:
        score += 20

    # presence of key sections
    if "experience" in text:
        score += 10
    if "education" in text:
        score += 10

    return min(score, 100)


def suggest_roles(found_skills: list[str]) -> list[str]:
    """Return a list of job roles that match the candidate's skills.

    A role is considered a match if all of its required skills are present
    in *found_skills*.  The `roles` dictionary is defined in
    :pyfile:`skills.py`.
    """

    matches: list[str] = []
    skillset = {s.lower() for s in found_skills}
    for role, reqs in roles.items():
        if all(r.lower() in skillset for r in reqs):
            matches.append(role)
    return matches


def job_match(resume_text: str, job_description: str) -> float:
    """Compute percent similarity between resume and job description.

    Returns 0.0 if either document is empty or contains no valid tokens.
    """

    if not resume_text.strip() or not job_description.strip():
        return 0.0

    documents = [resume_text, job_description]
    cv = CountVectorizer(stop_words="english")
    try:
        matrix = cv.fit_transform(documents)
    except ValueError:
        # this happens when there are no tokens after stop word removal
        return 0.0

    similarity = cosine_similarity(matrix)[0][1]
    return round(similarity * 100, 2)


def detect_sections(text: str) -> list[str]:
    """Look for common resume section headers in the text.

    The search is case-insensitive and looks for known keywords.  It
    doesn\'t attempt to parse PDF structure, so results are approximate.
    """

    keywords = [
        "education",
        "experience",
        "skills",
        "projects",
        "certifications",
        "work experience",
        "professional experience",
        "summary",
    ]

    found_sections: list[str] = []
    lower = text.lower()
    for kw in keywords:
        if kw in lower:
            found_sections.append(kw)

    return found_sections

def resume_suggestions(text, found_skills):

    suggestions = []

    # resume length check
    if len(text.split()) < 300:
        suggestions.append("Add more details about your projects and experience.")

    # check for experience
    if "experience" not in text:
        suggestions.append("Add an Experience section with internships or projects.")

    # check for projects
    if "projects" not in text:
        suggestions.append("Include a Projects section to show your work.")

    # check for skills
    if len(found_skills) < 5:
        suggestions.append("Add more technical skills relevant to the job role.")

    # check for certifications
    if "certification" not in text and "certifications" not in text:
        suggestions.append("Add certifications to increase credibility.")

    # action verbs
    suggestions.append("Use strong action verbs like Developed, Built, Implemented.")

    # ATS formatting tip
    suggestions.append("Use simple formatting and avoid images or tables for ATS systems.")

    return suggestions