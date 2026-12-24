from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"

st.set_page_config(page_title="Hiring Radar — Phase 1", page_icon="🎯", layout="wide")
st.title("🎯 Hiring Radar — Job Market Intelligence")
st.caption("Phase 1 • Static job-market and resume-match analytics • 7,732 processed postings")


@st.cache_data
def load_data():
    job_scores = pd.read_csv(PROCESSED / "job_match_scores.csv")
    job_skills = pd.read_csv(PROCESSED / "job_skills.csv")
    skill_roi = pd.read_csv(PROCESSED / "skill_roi.csv")
    return job_scores, job_skills, skill_roi


job_scores, job_skills, skill_roi = load_data()

roles = sorted(job_scores["title"].dropna().unique())
modes = sorted(job_scores["onsite_remote"].dropna().unique())

selected_roles = st.sidebar.multiselect("Role", roles)
selected_modes = st.sidebar.multiselect("Work mode", modes)

filtered_jobs = job_scores.copy()
if selected_roles:
    filtered_jobs = filtered_jobs[filtered_jobs["title"].isin(selected_roles)]
if selected_modes:
    filtered_jobs = filtered_jobs[filtered_jobs["onsite_remote"].isin(selected_modes)]

filtered_skills = job_skills[job_skills["job_id"].isin(filtered_jobs["job_id"])]

top_skills = (
    filtered_skills.groupby(["skill", "category"])["job_id"]
    .nunique()
    .reset_index(name="posting_count")
    .sort_values("posting_count", ascending=False)
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("📊 Postings", f"{len(filtered_jobs):,}")
c2.metric("🧩 Skills Detected", f"{filtered_skills['skill'].nunique():,}")
c3.metric("🎯 Avg Match", f"{filtered_jobs['match_percent'].mean():.1f}%" if len(filtered_jobs) else "—")
c4.metric("🏆 Best Match", f"{filtered_jobs['match_percent'].max():.1f}%" if len(filtered_jobs) else "—")

left, right = st.columns([1.2, 1])

with left:
    st.subheader("🔥 Most Demanded Skills")
    if not top_skills.empty:
        fig = px.bar(
            top_skills.head(12),
            x="posting_count",
            y="skill",
            color="category",
            orientation="h",
            labels={"posting_count": "Postings", "skill": "Skill"},
        )
        fig.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No jobs match the selected filters.")

with right:
    st.subheader("💡 Skill ROI")
    st.dataframe(skill_roi.head(10), use_container_width=True, hide_index=True)

st.subheader("🎯 Best Matching Jobs")
display_cols = [
    "title", "company", "location", "onsite_remote",
    "match_percent", "matched_skills", "missing_skills"
]
available = [c for c in display_cols if c in filtered_jobs.columns]
st.dataframe(
    filtered_jobs[available].sort_values("match_percent", ascending=False).head(50),
    use_container_width=True,
    hide_index=True,
)
