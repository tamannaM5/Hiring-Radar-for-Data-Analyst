"""One command to rebuild everything:  python run_pipeline.py [--resume path/to/resume.pdf]

raw files -> clean + deduplicate -> extract skills -> score a resume -> SQLite -> reports
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

import pandas as pd  # noqa: E402

from hiring_radar import config, ingest, insights, scoring  # noqa: E402
from hiring_radar.clean import clean  # noqa: E402
from hiring_radar.database import build_database, run_named_queries  # noqa: E402
from hiring_radar.resume import read_resume_path, resume_skills  # noqa: E402
from hiring_radar.skills import extract_job_skills  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--resume", default=str(config.SAMPLE_RESUME), help="PDF / DOCX / TXT resume")
    ap.add_argument("--threshold", type=float, default=70.0, help="match %% that counts as a strong fit")
    args = ap.parse_args(argv)

    config.PROCESSED.mkdir(parents=True, exist_ok=True)
    config.REPORTS.mkdir(parents=True, exist_ok=True)

    # 1. ingest -------------------------------------------------------------
    frames = ingest.load_linkedin()
    india_frames, india_reports = ingest.load_drop_in()
    frames += india_frames + ingest.load_manual()
    for rep in india_reports:
        print(f"[india drop-in] {rep['file']}: {rep['rows']} rows | mapped={list(rep['mapped'].values())} | unmapped={rep['unmapped']}"
              + (f" | ERROR: {rep['error']}" if "error" in rep else ""))
    if not frames:
        raise SystemExit("No raw data found. Put LinkedIn CSVs in data/raw/ or India CSVs in data/raw/india/.")

    # 2. clean + dedup --------------------------------------------------------
    jobs, funnel = clean(frames)
    jobs.drop(columns=["dedup_key"]).to_csv(config.PROCESSED / "jobs_clean.csv", index=False)
    (config.PROCESSED / "cleaning_funnel.json").write_text(json.dumps(funnel, indent=2))
    print("[clean]", json.dumps(funnel))

    # 3. skills ---------------------------------------------------------------
    job_skills = extract_job_skills(jobs)
    job_skills.to_csv(config.PROCESSED / "job_skills.csv", index=False)
    print(f"[skills] {len(job_skills)} job-skill rows over {job_skills['job_id'].nunique()} of {len(jobs)} postings")

    # 4. resume + scoring -----------------------------------------------------
    text = read_resume_path(args.resume)
    my_skills = resume_skills(text)
    print(f"[resume] {Path(args.resume).name}: {len(my_skills)} skills -> {sorted(my_skills)}")
    scored = scoring.score_jobs(jobs, job_skills, my_skills)
    scored.drop(columns=["dedup_key"]).to_csv(config.PROCESSED / "job_match_scores.csv", index=False)
    roi = scoring.skill_roi(scored, job_skills, my_skills, args.threshold)
    roi.to_csv(config.PROCESSED / "skill_roi.csv", index=False)

    # 5. market tables --------------------------------------------------------
    insights.skill_demand(jobs, job_skills).to_csv(config.PROCESSED / "skill_demand_summary.csv", index=False)
    insights.demand_by_group(jobs, job_skills, "market").to_csv(config.PROCESSED / "skill_share_by_market.csv")
    insights.demand_by_group(jobs, job_skills, "level").to_csv(config.PROCESSED / "skill_share_by_level.csv")
    insights.cooccurrence(job_skills).to_csv(config.PROCESSED / "skill_pairs.csv", index=False)
    insights.salary_summary(jobs).to_csv(config.PROCESSED / "salary_summary.csv", index=False)

    # 6. database + SQL -------------------------------------------------------
    db = build_database(jobs, job_skills, my_skills)
    for name, frame in run_named_queries(db).items():
        frame.to_csv(config.PROCESSED / f"sql_{name}.csv", index=False)
    print(f"[sql] database written: {db.name}")

    # 7. reports --------------------------------------------------------------
    from hiring_radar.report import build_insight_report
    from hiring_radar.dashboard import build_dashboard
    build_insight_report(jobs, job_skills, scored, roi, funnel, my_skills, Path(args.resume).name)
    build_dashboard(jobs, job_skills, funnel)
    print("[reports] reports/insight_report.md, reports/dashboard.html")


if __name__ == "__main__":
    main()
