import pytest

from analyzer import (
    extract_skills,
    calculate_ats_score,
    job_match,
    detect_sections,
    suggest_roles,
    resume_suggestions,
)


def test_extract_skills_basic():
    text = "I know Python and machine learning."
    found, missing = extract_skills(text)
    assert "python" in found
    assert "machine learning" in found
    assert "java" in missing


def test_extract_skills_no_partial():
    # javascript should not trigger java
    found, _ = extract_skills("Experienced Javascript developer")
    assert "javascript" in found
    assert "java" not in found


def test_calculate_ats_score():
    base = "experience education python java"
    score = calculate_ats_score(base, ["python", "java"])
    assert isinstance(score, int)
    assert 0 <= score <= 100


def test_job_match_empty():
    assert job_match("", "some") == 0.0
    assert job_match("some", "") == 0.0


def test_job_match_similarity():
    sim = job_match("python developer", "looking for python dev")
    assert sim > 0


def test_detect_sections():
    secs = detect_sections("Education\nWork Experience\n")
    assert "education" in secs
    assert any("experience" in s for s in secs)


def test_suggest_roles():
    roles = suggest_roles(["python", "machine learning", "pandas", "numpy", "sql", "data analysis"])
    assert "data scientist" in roles


def test_resume_suggestions():
    # minimal resume lacking sections and skills
    text = "Python"
    found, missing = extract_skills(text)
    tips = resume_suggestions(text, found)
    assert isinstance(tips, list)
    assert any("Experience" in tip or "experience" in tip for tip in tips)
    assert any("skills" in tip.lower() for tip in tips)
