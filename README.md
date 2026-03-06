# AI Resume Analyzer

Simple Flask application that analyzes a PDF resume and compares it to a
job description.  Features include:

* Skill extraction using a predefined list (`skills.py`).
* Basic ATS scoring heuristics.
* Cosine similarity-based job-match percentage using `scikit-learn`.
* Detection of common resume sections.
* Role suggestions based on matched skills.
* Automatic ATS improvement tips (e.g. missing sections, more skills, formatting advice).
* Upload handling with validation and cleanup.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate    # Windows PowerShell
pip install -r requirements.txt
```

## Running

```bash
.venv\Scripts\python app.py
```

Open http://127.0.0.1:5000/ in your browser.

## Testing

Tests use `pytest` and cover both the core logic (`tests/test_analyzer.py`)
and the Flask view layer (`tests/test_app.py`). Run them with:

```bash
.venv\Scripts\python -m pytest
```


## Extending

* Add new skills/roles in `skills.py`.
* Improve the ATS scoring algorithm in `analyzer.calculate_ats_score`.
* Customize `analyzer.resume_suggestions` to provide more tailored advice.
* Add or modify styles in `static/styles.css` to change the look and feel of the UI.
* Enhance PDF parsing by sanitizing text or handling other formats.

---

Enjoy! 🛠️