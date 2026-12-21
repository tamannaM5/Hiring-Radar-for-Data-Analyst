"""Skill taxonomy + extraction. One implementation used for BOTH jobs and resumes."""
from __future__ import annotations

import re
from functools import lru_cache

import pandas as pd

from .config import TAXONOMY_PATH

# Custom boundaries instead of \b so terms like "c++", "a/b testing", ".net" behave.
_LEFT = r"(?<![a-z0-9+#])"
_RIGHT = r"(?![a-z0-9+#])"


def load_taxonomy(path=TAXONOMY_PATH) -> pd.DataFrame:
    tax = pd.read_csv(path, dtype=str).fillna("")
    if tax["skill"].duplicated().any():
        dups = tax.loc[tax["skill"].duplicated(), "skill"].tolist()
        raise ValueError(f"Duplicate skills in taxonomy: {dups}")
    return tax


def build_pattern(synonyms: list[str], exclude_followed_by: str = "") -> str:
    terms = sorted({s.strip().lower() for s in synonyms if s.strip()}, key=len, reverse=True)
    body = "|".join(re.escape(t) for t in terms)
    pat = f"{_LEFT}(?:{body}){_RIGHT}"
    if exclude_followed_by.strip():
        pat += rf"(?!\s+{re.escape(exclude_followed_by.strip().lower())})"
    return pat


@lru_cache(maxsize=4)
def compiled_taxonomy(path=TAXONOMY_PATH):
    tax = load_taxonomy(path)
    rows = []
    for _, r in tax.iterrows():
        # synonyms are EXPLICIT: the skill name is not auto-added (bare "r" / "spark" are too ambiguous)
        terms = r["synonyms"].split("|")
        pat = build_pattern(terms, r["exclude_followed_by"])
        rows.append((r["skill"], r["category"], re.compile(pat)))
    return rows


def normalize_text(text: str) -> str:
    text = (text or "").lower().replace("\u00a0", " ")
    return re.sub(r"[ \t\r\f\v]+", " ", text)


def extract_skills(text: str, path=TAXONOMY_PATH) -> set[str]:
    norm = normalize_text(text)
    return {skill for skill, _cat, rx in compiled_taxonomy(path) if rx.search(norm)}


def skill_category_map(path=TAXONOMY_PATH) -> dict[str, str]:
    return {skill: cat for skill, cat, _ in compiled_taxonomy(path)}


def extract_job_skills(jobs: pd.DataFrame) -> pd.DataFrame:
    """Return long table job_id, skill, category. Uses title + description + skills_text."""
    cats = skill_category_map()
    rows = []
    for job_id, title, desc, skills_text in zip(
        jobs["job_id"], jobs["title"], jobs["description"], jobs.get("skills_text", [""] * len(jobs))
    ):
        text = f"{title} {desc} {skills_text}"
        for skill in sorted(extract_skills(text)):
            rows.append({"job_id": job_id, "skill": skill, "category": cats[skill]})
    return pd.DataFrame(rows, columns=["job_id", "skill", "category"])
