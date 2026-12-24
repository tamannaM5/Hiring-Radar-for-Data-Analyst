"""Hiring Radar: upload ANY resume, get matches, gaps and a learn-next list.

Run:  streamlit run app/streamlit_app.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from hiring_radar import config, insights, scoring  # noqa: E402
from hiring_radar.resume import ResumeError, read_resume, resume_skills, validate_text  # noqa: E402
from hiring_radar.skills import extract_skills  # noqa: E402

st.set_page_config(page_title="Hiring Radar", layout="wide")


@st.cache_data
def load_data():
    jobs = pd.read_csv(config.PROCESSED / "jobs_clean.csv")
    job_skills = pd.read_csv(config.PROCESSED / "job_skills.csv")
    return jobs, job_skills


if not (config.PROCESSED / "jobs_clean.csv").exists():
    st.error("No processed data found. Run `python run_pipeline.py` first.")
    st.stop()

jobs, job_skills = load_data()

# ------------------------------------------------------------------ sidebar
st.sidebar.header("1. Your resume")
source = st.sidebar.radio("Resume input", ["Upload file", "Paste text", "Use demo resume"], index=2)
resume_text, resume_name = "", "demo resume"
try:
    if source == "Upload file":
        up = st.sidebar.file_uploader("PDF, DOCX or TXT", type=["pdf", "docx", "txt"])
        if up is not None:
            resume_text, resume_name = read_resume(up.getvalue(), up.name), up.name
    elif source == "Paste text":
        pasted = st.sidebar.text_area("Paste your resume", height=220)
        if pasted.strip():
            resume_text, resume_name = validate_text(pasted, "pasted text"), "pasted resume"
    else:
        resume_text = config.SAMPLE_RESUME.read_text(encoding="utf-8")
except ResumeError as exc:
    st.sidebar.error(str(exc))

st.sidebar.header("2. Filters")
markets = sorted(jobs["market"].unique())
market_sel = st.sidebar.multiselect("Market", markets, default=markets)
levels = ["Entry", "Mid", "Senior", "Unspecified"]
level_sel = st.sidebar.multiselect("Level", levels, default=levels)
threshold = st.sidebar.slider("Count a posting as a strong fit at (% match)", 40, 90, 70, 5)

st.title("Hiring Radar")
n_india = int((jobs["market"] == "India").sum())
dates = pd.to_datetime(jobs["posted_date"], errors="coerce")
span = f"{dates.min():%b %Y} to {dates.max():%b %Y}" if dates.notna().any() else "unknown dates"
if n_india == 0:
    st.warning(
        f"The bundled data has **0 India postings** ({', '.join(markets)}; {span}). "
        "Add India job files to `data/raw/india/` and run `python run_pipeline.py` to include them.")
else:
    st.info(f"{n_india} India postings of {len(jobs)} total ({span}).")

if not resume_text:
    st.info("Choose a resume in the sidebar to see your matches.")
    st.stop()

try:
    my_skills = resume_skills(resume_text)
except ResumeError as exc:
    st.error(str(exc))
    st.stop()

view_jobs = jobs[jobs["market"].isin(market_sel) & jobs["level"].isin(level_sel)]
view_skills = job_skills[job_skills["job_id"].isin(view_jobs["job_id"])]
scored = scoring.score_jobs(view_jobs, view_skills, my_skills)
roi = scoring.skill_roi(scored, view_skills, my_skills, float(threshold))
usable = scored[~scored["low_signal"]]

st.subheader(f"Skills found in {resume_name}")
st.write(" ".join(f"`{s}`" for s in sorted(my_skills)))
c1, c2, c3 = st.columns(3)
c1.metric("Postings in view", len(view_jobs))
c2.metric(f"Strong fits ({threshold}%+)", int((usable["match_percent"] >= threshold).sum()))
c3.metric("Median match", f"{usable['match_percent'].median():.0f}%" if len(usable) else "n/a")

tab_match, tab_roi, tab_market, tab_check, tab_data = st.tabs(
    ["Best matches", "Learn next", "Market demand", "Check one job", "Data quality"])

with tab_match:
    show = usable.sort_values(["match_percent", "matched_skill_count"], ascending=False).head(50)
    st.dataframe(show[["title", "company", "location", "market", "level", "match_percent", "missing_skills", "url"]],
                 use_container_width=True, hide_index=True,
                 column_config={"url": st.column_config.LinkColumn("link")})
    st.caption(f"Postings with fewer than {config.MIN_SKILLS_FOR_RANKING} detected skills are hidden: a 1-of-1 match is not a real 100% fit.")

with tab_roi:
    st.write("**Unlocks** = postings that move from below the threshold to a strong match if you add only that skill.")
    st.dataframe(roi.head(15), use_container_width=True, hide_index=True)
    if len(roi):
        st.bar_chart(roi.head(10).set_index("skill")["jobs_crossing"])

with tab_market:
    dem = insights.skill_demand(view_jobs, view_skills)
    st.dataframe(dem.head(25)[["skill", "category", "postings", "share_pct", "ci_low", "ci_high"]],
                 use_container_width=True, hide_index=True)
    st.bar_chart(dem.head(15).set_index("skill")["share_pct"])
    st.caption("Share of postings that mention each skill, with a 95% confidence interval (Wilson).")

with tab_check:
    st.write("Paste one job description to see how your resume fits it.")
    jd = st.text_area("Job description", height=200)
    if jd.strip():
        need = extract_skills(jd)
        if not need:
            st.warning("No known skills detected in that text.")
        else:
            have, lack = need & my_skills, need - my_skills
            st.metric("Match", f"{100 * len(have) / len(need):.0f}%")
            st.write("**You have:** " + (", ".join(sorted(have)) or "none"))
            st.write("**Missing:** " + (", ".join(sorted(lack)) or "none"))
            with st.expander("Save this posting to the dataset"):
                t = st.text_input("Job title")
                co = st.text_input("Company | location (e.g. Infosys | Pune)")
                if st.button("Save") and t and co:
                    fname = re.sub(r"[^a-z0-9]+", "_", t.lower())[:40] + f"_{abs(hash(jd)) % 10000}.txt"
                    config.MANUAL_DIR.mkdir(parents=True, exist_ok=True)
                    (config.MANUAL_DIR / fname).write_text(f"{t}\n{co}\n{jd}", encoding="utf-8")
                    st.success("Saved. Re-run `python run_pipeline.py` to include it.")

with tab_data:
    import json
    funnel = json.loads((config.PROCESSED / "cleaning_funnel.json").read_text())
    st.write("**Cleaning funnel** (why the row count drops):")
    st.json(funnel)
    st.write("Postings by market and level:")
    st.dataframe(pd.crosstab(jobs["market"], jobs["level"]), use_container_width=True)
