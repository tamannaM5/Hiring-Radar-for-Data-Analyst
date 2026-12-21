"""Load raw job files into ONE canonical schema.

Canonical columns:
  title, company, location, description, skills_text, salary_raw, posted_date,
  seniority_raw, work_mode, url, source, market_hint

The India drop-in loader maps common Kaggle / Naukri / LinkedIn column names, so a
downloaded dataset usually works without editing code. Anything it can't map is
reported, never silently ignored.
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from . import config

CANONICAL = [
    "title", "company", "location", "description", "skills_text", "salary_raw",
    "posted_date", "seniority_raw", "work_mode", "url", "source", "market_hint",
]

# canonical column -> accepted source column names (compared after normalising)
ALIASES = {
    "title": ["title", "job title", "jobtitle", "job_title", "designation", "role", "position"],
    "company": ["company", "company name", "companyname", "company_name", "organization", "employer"],
    "location": ["location", "job location", "joblocation", "job_location", "city", "locations"],
    "description": ["description", "job description", "jobdescription", "job_description", "jd", "details", "summary"],
    "skills_text": ["skills", "key skills", "keyskills", "skill", "tagsandskills", "tags", "it skills", "required skills", "skills_required", "skills required"],
    "salary_raw": ["salary", "salary raw", "salary range", "salaryrange", "salary_range", "package", "ctc"],
    "posted_date": ["posted_date", "posted date", "date posted", "posted", "date", "post date", "listing date", "posted_date_raw", "posted date raw"],
    "seniority_raw": ["seniority", "seniority level", "experience level", "experience", "exp", "experience required", "work experience", "experience_raw", "experience raw"],
    "work_mode": ["onsite_remote", "work mode", "work type", "workplace type", "remote"],
    "url": ["link", "url", "job url", "job link", "joblink", "apply link"],
}


def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", str(name).lower().replace("_", " ")).strip()


def map_columns(df: pd.DataFrame) -> tuple[pd.DataFrame, dict, list]:
    """Rename df columns to canonical names. Returns (df, mapping, unmapped_columns)."""
    lookup = {_norm(a): canon for canon, alist in ALIASES.items() for a in alist}
    mapping, used = {}, set()
    for col in df.columns:
        canon = lookup.get(_norm(col))
        if canon and canon not in used:
            mapping[col] = canon
            used.add(canon)
    unmapped = [c for c in df.columns if c not in mapping]
    out = df.rename(columns=mapping)[list(mapping.values())].copy()
    for c in CANONICAL:
        if c not in out.columns:
            out[c] = ""
    return out, mapping, unmapped


def _load_linkedin_file(path: Path, market_hint: str) -> pd.DataFrame:
    raw = pd.read_csv(path)
    df, _, _ = map_columns(raw)
    # LinkedIn scrape stores seniority inside a stringified list-of-dicts in `criteria`
    if "criteria" in raw.columns:
        df["seniority_raw"] = raw["criteria"].map(_seniority_from_criteria)
    df["source"] = path.name
    df["market_hint"] = market_hint
    return df[CANONICAL]


def _seniority_from_criteria(val) -> str:
    m = re.search(r"'Seniority level':\s*'([^']+)'", str(val))
    return m.group(1) if m else ""


def load_linkedin() -> list[pd.DataFrame]:
    frames = []
    for path, hint in config.LINKEDIN_SOURCES:
        if path.exists():
            frames.append(_load_linkedin_file(path, hint))
    return frames


def load_drop_in(folder: Path | None = None) -> tuple[list[pd.DataFrame], list[dict]]:
    """Ingest every CSV/XLSX in data/raw/india. Returns frames + a report per file."""
    folder = folder or config.INDIA_DROP_IN
    frames, reports = [], []
    for path in sorted(folder.glob("*")):
        if path.suffix.lower() not in {".csv", ".xlsx", ".xls"}:
            continue
        raw = pd.read_csv(path, encoding_errors="replace") if path.suffix.lower() == ".csv" else pd.read_excel(path)
        df, mapping, unmapped = map_columns(raw)
        df["source"] = path.name
        df["market_hint"] = "India"
        reports.append({"file": path.name, "rows": len(df), "mapped": mapping, "unmapped": unmapped})
        if not (df["title"].astype(str).str.len() > 0).any():
            reports[-1]["error"] = "no title column recognised; rename your title column to 'title'"
            continue
        frames.append(df[CANONICAL])
    return frames, reports


def load_manual(folder: Path | None = None) -> list[pd.DataFrame]:
    """Pasted job descriptions: one .txt per job. First line = title, second = company | location."""
    folder = folder or config.MANUAL_DIR
    rows = []
    for path in sorted(folder.glob("*.txt")):
        lines = [l.strip() for l in path.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
        if len(lines) < 3:
            continue
        company, _, location = lines[1].partition("|")
        rows.append({
            "title": lines[0], "company": company.strip(), "location": location.strip(),
            "description": "\n".join(lines[2:]), "skills_text": "", "salary_raw": "",
            "posted_date": "", "seniority_raw": "", "work_mode": "", "url": "",
            "source": path.name, "market_hint": "India" if re.search(config.INDIA_PATTERN, location.lower()) else "",
        })
    return [pd.DataFrame(rows, columns=CANONICAL)] if rows else []
