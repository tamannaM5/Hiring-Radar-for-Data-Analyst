"""Build the SQLite database and run the named SQL analysis queries."""
from __future__ import annotations

import re
import sqlite3

import pandas as pd

from . import config
from .skills import load_taxonomy

DB_PATH = config.PROCESSED / "hiring_radar.sqlite"


def build_database(jobs: pd.DataFrame, job_skills: pd.DataFrame, my_skills: set[str], db_path=DB_PATH):
    if db_path.exists():
        db_path.unlink()
    tax = load_taxonomy()[["skill", "category"]]
    cols = ["job_id", "title", "company", "location", "market", "level", "role_family", "work_mode",
            "posted_date", "salary_min", "salary_max", "n_duplicates", "source", "url", "description"]
    with sqlite3.connect(db_path) as conn:
        conn.executescript((config.SQL_DIR / "01_schema.sql").read_text())
        conn.execute("PRAGMA foreign_keys = ON")
        jobs[cols].to_sql("job_postings", conn, if_exists="append", index=False)
        tax.to_sql("skills", conn, if_exists="append", index=False)
        job_skills[["job_id", "skill"]].drop_duplicates().to_sql("job_skills", conn, if_exists="append", index=False)
        pd.DataFrame({"skill": sorted(my_skills)}).to_sql("resume_skills", conn, if_exists="append", index=False)
        conn.commit()
    return db_path


def run_named_queries(db_path=DB_PATH) -> dict[str, pd.DataFrame]:
    text = (config.SQL_DIR / "02_analysis_queries.sql").read_text()
    blocks = re.split(r"-- name:\s*", text)[1:]
    out = {}
    with sqlite3.connect(db_path) as conn:
        for block in blocks:
            name, _, sql = block.partition("\n")
            out[name.strip()] = pd.read_sql_query(sql.strip().rstrip(";"), conn)
    return out
