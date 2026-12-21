"""Read a resume (PDF / DOCX / TXT / pasted text) and extract skills.

Fails loudly: an empty or unreadable resume raises ResumeError instead of silently
producing 0% matches for every job (the bug in the first version of this project).
"""
from __future__ import annotations

import io
from pathlib import Path

from .skills import extract_skills


class ResumeError(ValueError):
    pass


MIN_RESUME_CHARS = 80


def _pdf_text(data: bytes) -> str:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def _docx_text(data: bytes) -> str:
    from docx import Document

    doc = Document(io.BytesIO(data))
    parts = [p.text for p in doc.paragraphs]
    for table in doc.tables:
        for row in table.rows:
            parts.extend(cell.text for cell in row.cells)
    return "\n".join(parts)


def read_resume(data: bytes, filename: str) -> str:
    ext = Path(filename).suffix.lower()
    try:
        if ext == ".pdf":
            text = _pdf_text(data)
        elif ext == ".docx":
            text = _docx_text(data)
        elif ext in {".txt", ".md"}:
            text = data.decode("utf-8", errors="replace")
        else:
            raise ResumeError(f"Unsupported file type '{ext}'. Upload a PDF, DOCX or TXT resume.")
    except ResumeError:
        raise
    except Exception as exc:  # corrupt file, encrypted PDF, etc.
        raise ResumeError(f"Could not read {filename}: {exc}") from exc
    return validate_text(text, source=filename)


def read_resume_path(path) -> str:
    path = Path(path)
    if not path.exists():
        raise ResumeError(f"Resume file not found: {path}. Provide a resume with --resume.")
    return read_resume(path.read_bytes(), path.name)


def validate_text(text: str, source: str = "resume") -> str:
    text = (text or "").strip()
    if len(text) < MIN_RESUME_CHARS:
        raise ResumeError(
            f"{source} has almost no readable text ({len(text)} characters). "
            "If it is a scanned/image PDF, export a text-based PDF or paste the text instead."
        )
    return text


def resume_skills(text: str) -> set[str]:
    skills = extract_skills(text)
    if not skills:
        raise ResumeError(
            "No known skills were detected in this resume. Check that it lists tools "
            "(e.g. SQL, Python, Power BI) as text, not as images."
        )
    return skills
