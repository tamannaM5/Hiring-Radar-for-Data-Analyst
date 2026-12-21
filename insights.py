"""Market-level analysis: demand with confidence intervals, level and market splits, salary."""
from __future__ import annotations

import math

import pandas as pd


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return 0.0, 0.0
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return round(100 * (centre - half), 1), round(100 * (centre + half), 1)


def skill_demand(jobs: pd.DataFrame, job_skills: pd.DataFrame, subset_mask=None) -> pd.DataFrame:
    """Share of postings mentioning each skill (deduplicated postings) with 95% Wilson CI."""
    if subset_mask is not None:
        jobs = jobs[subset_mask]
        job_skills = job_skills[job_skills["job_id"].isin(jobs["job_id"])]
    n = len(jobs)
    d = job_skills.groupby(["skill", "category"])["job_id"].nunique().reset_index(name="postings")
    d["share_pct"] = (100 * d["postings"] / max(n, 1)).round(1)
    ci = d["postings"].map(lambda k: wilson_ci(int(k), n))
    d["ci_low"] = [c[0] for c in ci]
    d["ci_high"] = [c[1] for c in ci]
    d["n_postings"] = n
    return d.sort_values("postings", ascending=False).reset_index(drop=True)


def demand_by_group(jobs: pd.DataFrame, job_skills: pd.DataFrame, group_col: str, top_n: int = 15) -> pd.DataFrame:
    """Skill share (%) per group value (market / level / role_family), top skills overall."""
    top = job_skills.groupby("skill")["job_id"].nunique().nlargest(top_n).index
    sizes = jobs.groupby(group_col).size()
    merged = job_skills[job_skills["skill"].isin(top)].merge(jobs[["job_id", group_col]], on="job_id")
    piv = merged.groupby(["skill", group_col])["job_id"].nunique().unstack(fill_value=0)
    share = (piv.div(sizes, axis=1) * 100).round(1)
    return share.loc[top]


def cooccurrence(job_skills: pd.DataFrame, min_jobs: int = 10, top_n: int = 20) -> pd.DataFrame:
    a = job_skills[["job_id", "skill"]]
    pairs = a.merge(a, on="job_id")
    pairs = pairs[pairs["skill_x"] < pairs["skill_y"]]
    out = pairs.groupby(["skill_x", "skill_y"]).size().reset_index(name="jobs_together")
    return out[out["jobs_together"] >= min_jobs].sort_values("jobs_together", ascending=False).head(top_n).reset_index(drop=True)


def salary_summary(jobs: pd.DataFrame, min_n: int = 30) -> pd.DataFrame:
    """Median annualised salary by market, only where >= min_n postings disclose pay.
    Currency is whatever the posting showed ($ in this data; USD/CAD/ZAR are NOT converted)."""
    s = jobs.dropna(subset=["salary_min"]).copy()
    s["mid"] = (s["salary_min"] + s["salary_max"]) / 2
    g = s.groupby("market")["mid"].agg(n_with_salary="count", median_midpoint="median").reset_index()
    g["median_midpoint"] = g["median_midpoint"].round(0)
    g = g[g["n_with_salary"] >= min_n]
    return g.reset_index(drop=True)
