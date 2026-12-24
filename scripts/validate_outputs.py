"""Validate the generated Hiring Radar CSV outputs. Run from repository root."""
from __future__ import annotations
import json
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw" / "india" / "india_analyst_jobs.csv"
OUT = DATA / "processed"
errors: list[str] = []
checks: list[str] = []

def check(condition: bool, ok: str, fail: str) -> None:
    (checks if condition else errors).append(ok if condition else fail)

def read_csv(name: str) -> pd.DataFrame:
    path = OUT / name
    if not path.exists():
        errors.append(f"Missing required output: {path.relative_to(ROOT)}")
        return pd.DataFrame()
    return pd.read_csv(path)

if not RAW.exists():
    errors.append("Missing bundled raw India dataset: data/raw/india/india_analyst_jobs.csv")
else:
    raw = pd.read_csv(RAW, low_memory=False)
    check(len(raw) == 4280, f"Raw dataset rows: {len(raw)}", f"Expected 4,280 raw rows; found {len(raw)}")
    check(raw["job_id"].notna().all() and raw["job_id"].is_unique,
          "Raw source job IDs are present and unique", "Raw source job IDs are missing or duplicated")

jobs = read_csv("jobs_clean.csv")
skills = read_csv("job_skills.csv")
scores = read_csv("job_match_scores.csv")
demand = read_csv("skill_demand_summary.csv")
roi = read_csv("skill_roi.csv")

if not jobs.empty:
    check(jobs["job_id"].notna().all() and jobs["job_id"].is_unique,
          f"Processed jobs have {len(jobs)} unique IDs", "Processed job IDs are missing or duplicated")
    check(len(jobs) == 3329, f"Processed posting count: {len(jobs)}", f"Expected 3,329 processed postings; found {len(jobs)}")
    check(set(jobs["market"].dropna().unique()) == {"India"},
          "All processed postings are classified as India", f"Unexpected market values: {jobs['market'].value_counts(dropna=False).to_dict()}")
    check(not ((jobs["salary_min"].fillna(0) <= 0) & jobs["salary_min"].notna()).any(),
          "No zero/negative salary lower bounds", "Zero/negative salary values remain in processed data")

if not skills.empty:
    check(not skills.duplicated(["job_id", "skill"]).any(),
          f"No duplicate job-skill pairs ({len(skills)} rows)", "Duplicate (job_id, skill) pairs found")
    check(set(skills["job_id"]).issubset(set(jobs["job_id"])),
          "Every skill row maps to a processed job", "Orphan job IDs found in job_skills.csv")

if not scores.empty and not jobs.empty:
    check(scores["job_id"].is_unique and set(scores["job_id"]) == set(jobs["job_id"]),
          "Resume score file has exactly one row per processed job", "Resume score IDs do not match processed jobs")
    valid = scores["required_skill_count"].gt(0)
    calc = (100 * scores.loc[valid, "matched_skill_count"] / scores.loc[valid, "required_skill_count"]).round(1)
    check(calc.equals(scores.loc[valid, "match_percent"].round(1)),
          "Match percentages reproduce from matched/required skill counts", "Match percentages do not reproduce from component counts")

if not demand.empty and not skills.empty:
    expected = skills.groupby(["skill", "category"])["job_id"].nunique().sort_values(ascending=False)
    actual = demand.set_index(["skill", "category"])["postings"].sort_values(ascending=False)
    check(expected.equals(actual), "Skill demand counts match distinct posting-skill data", "Skill demand summary does not match job_skills.csv")

funnel_path = OUT / "cleaning_funnel.json"
if funnel_path.exists():
    funnel = json.loads(funnel_path.read_text(encoding="utf-8"))
    check(funnel.get("scraped_rows") == 4280 and funnel.get("unique_postings") == len(jobs),
          "Cleaning funnel agrees with raw and processed row counts", "Cleaning funnel counts are inconsistent")
else:
    errors.append("Missing required output: data/processed/cleaning_funnel.json")

for item in checks:
    print(f"PASS  {item}")
for item in errors:
    print(f"FAIL  {item}")
print(f"\nResult: {len(checks)} passed, {len(errors)} failed")
sys.exit(1 if errors else 0)
