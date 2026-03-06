import io
import os
import pytest
from app import app
from fpdf import FPDF


def create_dummy_pdf(text: str, path: str):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.multi_cell(0, 10, text)
    pdf.output(path)


@pytest.fixture
def client(tmp_path, monkeypatch):
    # ensure uploads folder is isolated
    test_upload = tmp_path / "uploads"
    test_upload.mkdir()
    monkeypatch.setitem(app.config, "UPLOAD_FOLDER", str(test_upload))
    with app.test_client() as c:
        yield c


def test_index_get(client):
    r = client.get("/")
    assert r.status_code == 200
    assert b"AI Resume Analyzer" in r.data
    # external CSS file should be referenced
    assert b"styles.css" in r.data


def test_index_post_success(client, tmp_path):
    pdf_path = tmp_path / "resume.pdf"
    create_dummy_pdf("Python experience and education.", str(pdf_path))

    with open(pdf_path, "rb") as f:
        data = {
            "resume": (f, "resume.pdf"),
            "jobdesc": "Looking for Python developer",
        }
        r = client.post("/", data=data, content_type="multipart/form-data")
    assert r.status_code == 200
    assert b"ATS Score" in r.data
    assert b"Skills Found" in r.data
    # suggestions section should be present even for a simple resume
    assert b"ATS Improvement Tips" in r.data


def test_index_post_invalid_file(client):
    data = {"resume": (io.BytesIO(b"not pdf"), "resume.txt"), "jobdesc": ""}
    r = client.post("/", data=data, content_type="multipart/form-data", follow_redirects=True)
    assert b"Only PDF files are allowed" in r.data
