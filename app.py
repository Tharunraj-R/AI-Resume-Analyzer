import os
import uuid
from flask import Flask, render_template, request, flash, redirect, url_for
from werkzeug.utils import secure_filename
from pdfminer.high_level import extract_text
from analyzer import (
    extract_skills,
    calculate_ats_score,
    job_match,
    detect_sections,
    suggest_roles,
    resume_suggestions,
)

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.secret_key = os.urandom(24)  # needed for flashing messages

# Automatically create uploads folder
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def extract_resume_text(filepath: str) -> str:
    """Read a PDF and return its lowercased text.

    Any exceptions from pdfminer are propagated to the caller so that the
    route handler can report an error to the user.
    """

    text = extract_text(filepath)
    return text.lower()


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET", "POST"])
def index():
    result = None

    if request.method == "POST":
        resume_file = request.files.get("resume")
        job_desc = request.form.get("jobdesc", "").strip()

        if not resume_file or resume_file.filename == "":
            flash("Please select a resume to upload.")
            return redirect(request.url)

        if not allowed_file(resume_file.filename):
            flash("Only PDF files are allowed.")
            return redirect(request.url)

        # secure and unique filename
        orig_name = secure_filename(resume_file.filename)
        unique_name = f"{uuid.uuid4().hex}_{orig_name}"
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)

        resume_file.save(filepath)

        try:
            resume_text = extract_resume_text(filepath)
        except Exception as e:
            flash(f"Could not extract text from the resume: {e}")
            os.remove(filepath)
            return redirect(request.url)

        found, missing = extract_skills(resume_text)
        score = calculate_ats_score(resume_text, found)
        match = job_match(resume_text, job_desc)
        sections = detect_sections(resume_text)
        roles = suggest_roles(found)
        tips = resume_suggestions(resume_text, found)

        result = {
            "score": score,
            "found": found,
            "missing": missing,
            "match": match,
            "sections": sections,
            "roles": roles,
            "suggestions": tips,
        }

        # cleanup uploaded file
        try:
            os.remove(filepath)
        except OSError:
            pass

    return render_template("index.html", result=result)


if __name__ == "__main__":
    app.run(debug=True)