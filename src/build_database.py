from pathlib import Path
import sqlite3
import re

import pandas as pd

from score_resume import calculate_skill_roi, score_jobs


ROOT = Path(__file__).resolve().parents[1]

RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

DB_PATH = PROCESSED / "hiring_radar.sqlite"


def load_inputs():
    # Real filtered analytics jobs
    postings = pd.read_csv(
        PROCESSED / "analytics_jobs.csv"
    )

    postings.insert(
        0,
        "job_id",
        range(1, len(postings) + 1)
    )

    # Skill taxonomy
    taxonomy = pd.read_csv(
        RAW / "skill_taxonomy.csv"
    )

    # Skill-job mapping created in Phase 2
    job_skills = pd.read_csv(
        PROCESSED / "job_skills.csv"
    )

    return postings, taxonomy, job_skills


def build_resume_skills(taxonomy):
    resume_path = RAW / "sample_resume.txt"

    if not resume_path.exists():
        raise FileNotFoundError(
            f"Sample resume not found: {resume_path}. "
            "Add data/raw/sample_resume.txt before building match scores."
        )

    resume_text = resume_path.read_text(
        encoding="utf-8"
    ).lower()

    resume_rows = []

    for _, row in taxonomy.iterrows():

        skill = str(row["skill"])
        category = str(row["category"])
        synonyms = str(row.get("synonyms", ""))

        terms = [skill.lower()]

        if synonyms and synonyms != "nan":
            terms.extend(
                [
                    x.strip().lower()
                    for x in synonyms.split(",")
                    if x.strip()
                ]
            )

        found = 0

        for term in terms:
            pattern = rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])"
            if re.search(pattern, resume_text):
                found = 1
                break

        resume_rows.append(
            {
                "skill": skill,
                "category": category,
                "found_in_resume": found
            }
        )

    return pd.DataFrame(resume_rows)


def write_database(
    postings,
    taxonomy,
    job_skills,
    resume_skills
):
    PROCESSED.mkdir(
        parents=True,
        exist_ok=True
    )

    # Remove old database
    if DB_PATH.exists():
        DB_PATH.unlink()

    with sqlite3.connect(DB_PATH) as conn:

        postings.to_sql(
            "job_postings",
            conn,
            if_exists="replace",
            index=False
        )

        taxonomy.to_sql(
            "skills",
            conn,
            if_exists="replace",
            index=False
        )

        job_skills.to_sql(
            "job_skills",
            conn,
            if_exists="replace",
            index=False
        )

        resume_skills.to_sql(
            "resume_skills",
            conn,
            if_exists="replace",
            index=False
        )

        conn.commit()


def main():

    print("=" * 60)
    print("BUILDING HIRING RADAR DATABASE")
    print("=" * 60)

    # Load real data
    postings, taxonomy, job_skills = load_inputs()

    print("Real job postings:", len(postings))
    print(
        "Unique taxonomy skills:",
        taxonomy["skill"].nunique()
    )
    print(
        "Job-skill mappings:",
        len(job_skills)
    )

    # Resume skill analysis
    resume_skills = build_resume_skills(taxonomy)

    # --------------------------------------------------
    # Resume-job match scores
    # --------------------------------------------------

    job_scores = pd.DataFrame(
        score_jobs(
            job_skills,
            resume_skills
        )
    )

    job_scores = postings.merge(
        job_scores,
        on="job_id",
        how="left"
    )

    job_scores.to_csv(
        PROCESSED / "job_match_scores.csv",
        index=False
    )

    print(
        "Job match scores created:",
        len(job_scores)
    )

    # --------------------------------------------------
    # Skill ROI
    # --------------------------------------------------

    skill_roi = calculate_skill_roi(
        job_skills,
        resume_skills
    )

    skill_roi.to_csv(
        PROCESSED / "skill_roi.csv",
        index=False
    )

    print(
        "Skill ROI rows:",
        len(skill_roi)
    )

    # --------------------------------------------------
    # Build SQLite database
    # --------------------------------------------------

    write_database(
        postings,
        taxonomy,
        job_skills,
        resume_skills
    )

    # --------------------------------------------------
    # Skill demand
    # --------------------------------------------------

    skill_demand = (
        job_skills
        .groupby(
            ["skill", "category"]
        )["job_id"]
        .nunique()
        .reset_index(
            name="posting_count"
        )
        .sort_values(
            "posting_count",
            ascending=False
        )
    )

    skill_demand.to_csv(
        PROCESSED / "skill_demand_summary.csv",
        index=False
    )

    # --------------------------------------------------
    # Category demand
    # --------------------------------------------------

    category_demand = (
        job_skills
        .groupby("category")["job_id"]
        .nunique()
        .reset_index(
            name="posting_count"
        )
        .sort_values(
            "posting_count",
            ascending=False
        )
    )

    category_demand.to_csv(
        PROCESSED / "category_demand_summary.csv",
        index=False
    )

    # --------------------------------------------------
    # Final output
    # --------------------------------------------------

    print()
    print("=" * 60)
    print("DATABASE CREATED SUCCESSFULLY!")
    print("=" * 60)

    print(
        "Jobs:",
        len(postings)
    )

    print(
        "Skills:",
        taxonomy["skill"].nunique()
    )

    print(
        "Job-skill mappings:",
        len(job_skills)
    )

    print(
        "Database:",
        DB_PATH
    )

    print()
    print("Top 10 skills:")

    print(
        skill_demand
        .head(10)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()