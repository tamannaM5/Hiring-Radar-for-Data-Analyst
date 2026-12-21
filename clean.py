"""Cleaning: normalise text, detect market, classify level, parse salary, DEDUPLICATE."""
from __future__ import annotations

import hashlib
import re

import pandas as pd

from . import config

_WS = re.compile(r"\s+")


def _squash(s) -> str:
    return _WS.sub(" ", str(s if s == s and s is not None else "")).strip()


# ---------- market / geography ----------
def detect_market(location: str, hint: str) -> str:
    """India if the location really names India / an Indian city (not Indiana)."""
    loc = str(location).lower()
    if re.search(config.INDIA_PATTERN, loc):
        return "India"
    if hint == "India":
        return "India"
    if hint in {"USA", "Canada"}:
        return "North America"
    if hint == "Africa":
        return "Africa"
    return "Other"


# ---------- role family ----------
def role_family(title: str) -> str | None:
    t = str(title).lower()
    for family, kws in config.ROLE_KEYWORDS.items():
        if any(k in t for k in kws):
            return family
    if "analyst" in t or "analytics" in t:
        return "Other Analyst"
    return None


# ---------- experience level ----------
_ENTRY_TITLE = re.compile(r"\b(intern|internship|junior|jr\.?|graduate|fresher|entry|trainee|associate|apprentice)\b")
_SENIOR_TITLE = re.compile(r"\b(senior|sr\.?|lead|principal|manager|head|director|staff|vp)\b")


def classify_level(title: str, seniority_raw: str) -> str:
    t, s = str(title).lower(), str(seniority_raw).lower()
    if _SENIOR_TITLE.search(t) or "director" in s or "executive" in s:
        return "Senior"
    if _ENTRY_TITLE.search(t) or "entry" in s or "internship" in s:
        return "Entry"
    if "mid-senior" in s or "associate" in s:
        return "Mid"
    m = re.search(r"(\d+)\s*(?:-|to)?\s*(\d+)?\s*(?:\+)?\s*(?:years|yrs)", s)
    if m:  # Naukri-style "0-2 Yrs"
        lo = int(m.group(1))
        return "Entry" if lo <= 1 else ("Mid" if lo <= 5 else "Senior")
    return "Unspecified"


# ---------- salary ---------------------------------------------------------
def parse_salary(raw) -> tuple[float | None, float | None]:
    """Return annual salary in INR when the source uses Indian LPA/Lacs,
    otherwise preserve the original annualised numeric convention used by the
    North-American test fixtures. Unknown/undisclosed values return None.
    """
    text = str(raw).strip()
    low = text.lower()
    nums = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", text)]
    if not nums or "not disclosed" in low or "competitive" in low:
        return None, None

    lo, hi = (nums[0], nums[1]) if len(nums) >= 2 else (nums[0], nums[0])

    # Naukri-style Indian salary: "15-25 Lacs PA", "8-12 LPA", etc.
    if re.search(r"\b(?:lpa|lac|lacs|lakh|lakhs)\b", low):
        # Zero-floor or reversed ranges are not usable salary observations.
        if lo <= 0 or hi <= 0 or hi < lo:
            return None, None
        return lo * 100_000, hi * 100_000

    if hi < 1000:              # hourly rate -> annualise (2080 h/yr)
        lo, hi = lo * 2080, hi * 2080
    if not (10_000 <= lo <= 1_000_000):
        return None, None
    return lo, hi


# ---------- dedup ----------
def _dedup_key(company, title, description) -> str:
    desc = re.sub(r"[^a-z0-9]+", " ", str(description).lower()).strip()[:1500]
    raw = f"{re.sub(r'[^a-z0-9]+', ' ', str(company).lower()).strip()}|{re.sub(r'[^a-z0-9]+', ' ', str(title).lower()).strip()}|{desc}"
    return hashlib.md5(raw.encode()).hexdigest()


def clean(frames: list[pd.DataFrame]) -> tuple[pd.DataFrame, dict]:
    """Return (clean_jobs, funnel). Funnel records every row dropped and why."""
    df = pd.concat(frames, ignore_index=True)
    funnel = {"scraped_rows": len(df)}

    for col in ["title", "company", "location", "description", "skills_text", "salary_raw", "seniority_raw", "url", "work_mode"]:
        df[col] = df[col].map(_squash)

    df["role_family"] = df["title"].map(role_family)
    df = df[df["role_family"].notna()].copy()
    funnel["after_role_filter"] = len(df)

    text_len = (df["description"] + " " + df["skills_text"]).str.len()
    df = df[text_len >= config.MIN_DESCRIPTION_CHARS].copy()
    funnel["after_min_text_length"] = len(df)

    df["dedup_key"] = [_dedup_key(c, t, d) for c, t, d in zip(df["company"], df["title"], df["description"] + df["skills_text"])]
    # keep all locations a duplicate was posted in
    locs = df.groupby("dedup_key")["location"].agg(lambda s: " | ".join(sorted({x for x in s if x})[:5]))
    counts = df.groupby("dedup_key").size().rename("n_duplicates")
    df = df.drop_duplicates("dedup_key", keep="first").copy()
    df["locations_all"] = df["dedup_key"].map(locs)
    df["n_duplicates"] = df["dedup_key"].map(counts)
    funnel["unique_postings"] = len(df)

    df["market"] = [detect_market(l, h) for l, h in zip(df["location"], df["market_hint"])]
    df["level"] = [classify_level(t, s) for t, s in zip(df["title"], df["seniority_raw"])]
    sal = df["salary_raw"].map(parse_salary)
    df["salary_min"] = [a for a, _ in sal]
    df["salary_max"] = [b for _, b in sal]
    df["posted_date"] = pd.to_datetime(df["posted_date"], errors="coerce").dt.strftime("%Y-%m-%d")

    df = df.sort_values(["market", "source", "title"]).reset_index(drop=True)
    df.insert(0, "job_id", range(1, len(df) + 1))
    funnel["duplicates_removed"] = funnel["after_min_text_length"] - funnel["unique_postings"]
    funnel["by_market"] = df["market"].value_counts().to_dict()
    return df, funnel
