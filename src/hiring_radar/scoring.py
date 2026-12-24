"""Resume-to-job matching and Skill ROI."""
from __future__ import annotations

import pandas as pd

from .config import MIN_SKILLS_FOR_RANKING


def _job_skill_sets(job_skills: pd.DataFrame) -> dict[int, set[str]]:
    return job_skills.groupby("job_id")["skill"].agg(set).to_dict()


def score_jobs(jobs: pd.DataFrame, job_skills: pd.DataFrame, my_skills: set[str],
               min_skills: int = MIN_SKILLS_FOR_RANKING) -> pd.DataFrame:
    """One row per job. Jobs with < min_skills detected skills are flagged low_signal
    (a 1-of-1 skill match is not a real 100% fit)."""
    sets = _job_skill_sets(job_skills)
    rows = []
    for job_id, required in sets.items():
        matched = required & my_skills
        missing = required - my_skills
        rows.append({
            "job_id": job_id,
            "required_skill_count": len(required),
            "matched_skill_count": len(matched),
            "missing_skill_count": len(missing),
            "match_percent": round(100 * len(matched) / len(required), 1),
            "matched_skills": ", ".join(sorted(matched)),
            "missing_skills": ", ".join(sorted(missing)),
            "low_signal": len(required) < min_skills,
        })
    scores = pd.DataFrame(rows)
    out = jobs.merge(scores, on="job_id", how="left")
    # postings where no skill was detected: no match % (NaN), flagged low_signal
    for col in ["required_skill_count", "matched_skill_count", "missing_skill_count"]:
        out[col] = out[col].fillna(0).astype(int)
    out["low_signal"] = out["low_signal"].fillna(True).astype(bool)
    for col in ["matched_skills", "missing_skills"]:
        out[col] = out[col].fillna("")
    return out


def skill_roi(jobs_scored: pd.DataFrame, job_skills: pd.DataFrame, my_skills: set[str],
              threshold: float = 70.0) -> pd.DataFrame:
    """For each skill the resume LACKS:
       jobs_requiring   = postings that list the skill
       jobs_crossing    = postings that move from < threshold% match to >= threshold% if you learn it
       avg_match_gain   = mean match-% points gained across postings requiring it
    Ranked by jobs_crossing, then jobs_requiring. This is the 'learn this next' list."""
    ok = jobs_scored[~jobs_scored["low_signal"]]
    meta = ok.set_index("job_id")[["required_skill_count", "matched_skill_count"]]
    js = job_skills[job_skills["job_id"].isin(meta.index) & ~job_skills["skill"].isin(my_skills)]
    js = js.join(meta, on="job_id")
    js["gain"] = 100 / js["required_skill_count"]
    js["before"] = 100 * js["matched_skill_count"] / js["required_skill_count"]
    js["after"] = js["before"] + js["gain"]
    js["crosses"] = (js["before"] < threshold) & (js["after"] >= threshold)
    out = (js.groupby(["skill", "category"])
             .agg(jobs_requiring=("job_id", "nunique"),
                  jobs_crossing=("crosses", "sum"),
                  avg_match_gain=("gain", "mean"))
             .reset_index())
    out["avg_match_gain"] = out["avg_match_gain"].round(1)
    out["jobs_crossing"] = out["jobs_crossing"].astype(int)
    return out.sort_values(["jobs_crossing", "jobs_requiring", "skill"], ascending=[False, False, True]).reset_index(drop=True)


def fit_tier(pct: float) -> str:
    return "Strong (70%+)" if pct >= 70 else ("Good (50-69%)" if pct >= 50 else "Stretch (<50%)")
