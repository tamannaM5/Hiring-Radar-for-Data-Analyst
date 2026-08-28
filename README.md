# Hiring Radar — Job Market & Resume Match Analytics

Hiring Radar is a **Data Analytics + introductory Data Science portfolio project** that converts job-posting text into structured market insights and resume-to-job match scores.

## Phase 1: Static Analytics Baseline

This finalized Phase 1 version uses the verified processed dataset of **7,732 job postings**.

### Dataset Snapshot

| Metric | Value |
|---|---:|
| Raw job postings | 8,490 |
| Processed/analytics postings | **7,732** |
| Unique companies | 332 |
| Unique locations | 173 |
| Detected skills | 41 |
| Job-skill records | 39,787 |
| Average resume match | 66.7% |
| Best resume match | 100.0% |

**Pipeline:** raw job postings → cleaning/filtering → skill extraction → resume matching → analytics outputs → SQL/SQLite → dashboard.

## What the project answers

- Which skills are most demanded across the analyzed job market?
- Which roles and work modes appear most often?
- How strongly does the reference resume match available jobs?
- Which jobs have the highest skill-match percentage?
- Which missing skills could unlock more opportunities?
- How can job-market data support a practical learning plan?

## Key Market Signal

The highest-demand skill in the processed dataset is **SQL**, appearing in **5,233 postings**.

The highest-ranked Skill ROI recommendation is **Tableau**, with **2,705 jobs unlocked** under the project's matching logic.

### Work-mode distribution

- **Hybrid:** 2,623
- **Onsite:** 2,766
- **Remote:** 2,343

## Technology Stack

- Python
- Pandas / NumPy
- Streamlit
- SQL
- SQLite
- Power BI
- DAX
- HTML/CSS/JavaScript
- Text-based skill extraction and explainable matching

## Project Structure

```text
hiring-radar/
├── app/
│   └── streamlit_app.py
├── data/
│   └── processed/
│       ├── analytics_jobs.csv
│       ├── category_demand_summary.csv
│       ├── hiring_radar.sqlite
│       ├── job_match_scores.csv
│       ├── job_skills.csv
│       ├── resume_skill_scores.csv
│       ├── role_skill_matrix.csv
│       ├── skill_demand_summary.csv
│       └── skill_roi.csv
├── powerbi/
├── reports/
├── sql/
├── src/
├── .gitignore
├── README.md
├── PROJECT_STATUS.md
└── requirements.txt
```

## Running the Streamlit dashboard

```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

The dashboard reads the finalized processed files directly from `data/processed/`.

## Power BI

The processed CSV outputs can be imported into Power BI for:

1. Market Overview
2. Skill Demand
3. Resume Match
4. Skill ROI

The Power BI documentation in `powerbi/` is aligned to the actual Phase 1 column names.

## Limitations

Phase 1 is a **static analytical baseline**. It does not claim to fetch live job postings or automatically apply to jobs.

The matching approach is transparent, keyword/taxonomy based, so it can miss context such as negation, seniority nuance, or whether a skill is required versus preferred.

## Phase 2 Roadmap

The next version can extend this baseline with:

- Resume upload for new candidates
- Location-aware job discovery (Delhi / Noida / Gurugram)
- Fresh/live job-posting ingestion from permitted sources
- Experience-level suitability
- Semantic/embedding-based matching
- Explainable match reasons
- Candidate-specific ranking

Phase 2 remains separate so that this Phase 1 version stays reproducible and easy to evaluate.

## Portfolio Positioning

This project demonstrates an end-to-end analytics workflow:

**unstructured job text → structured data → exploratory analysis → skill intelligence → candidate matching → business-facing dashboard.**
