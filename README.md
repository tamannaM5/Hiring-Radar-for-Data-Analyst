# Hiring Radar — India Data Analyst Job Market & Resume Matcher

Hiring Radar analyses an included snapshot of India analyst job postings, extracts skills with a configurable keyword taxonomy, and compares a resume against postings. It helps answer two questions: which skills appear most often in this dataset, and which missing skill could move the most postings across a chosen resume-match threshold?

This is a **dataset analysis and resume-matching prototype**, not a live job-search engine. It does not fetch current vacancies or guarantee that a job is suitable or that a skill is mandatory.

## Verified data snapshot

The ZIP includes `data/raw/india/india_analyst_jobs.csv` (4,280 rows). The bundled pipeline produces:

| Stage | Postings |
|---|---:|
| Raw India analyst subset | 4,280 |
| After title/role filter | 4,174 |
| After minimum text-length filter (150 characters) | 3,845 |
| After de-duplication | 3,329 |
| Duplicate rows removed after text filter | 516 |

All retained postings are classified as India. Skill extraction detects at least one taxonomy skill in 2,253 postings; 1,076 have no detected taxonomy skill. The skill table contains 4,815 posting-skill rows.

The source file records a scrape date of **2025-06-10**. Posting-age values are relative labels, so exact posting dates cannot be reconstructed reliably. Treat this as a historical snapshot, not a live or representative census of the Indian job market.

See [`DATA_SOURCE.md`](DATA_SOURCE.md) and [`data/raw/india/README.md`](data/raw/india/README.md). The original source's redistribution licence has not been independently verified.

## What it does

- Maps common Naukri-style columns into a canonical job schema.
- Filters analyst-oriented titles and short job text.
- De-duplicates repeated postings.
- Extracts skills from job text using `config/skill_taxonomy.csv`.
- Calculates resume-to-posting skill coverage.
- Ranks missing skills by how many postings would cross a selected match threshold after adding one skill.
- Produces CSV outputs, a SQLite database, a Markdown report and a static HTML dashboard.
- Provides a Streamlit app that accepts PDF, DOCX or TXT resumes, pasted text, or a demo resume.

## Run from a fresh clone

Use Python 3.10+ (recommended), then from the repository root:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python run_pipeline.py
python run_pipeline.py --resume path/to/your_resume.pdf
streamlit run app/streamlit_app.py
```

The pipeline reads CSV/XLSX files in `data/raw/india/`, optional LinkedIn files in `data/raw/`, and manually saved postings in `data/raw/manual/`. It regenerates processed outputs and reports. The default resume is `data/sample_resume.txt`.

**GitHub clone note:** `.gitignore` intentionally excludes the raw India CSV pending confirmation of its redistribution licence. The ready-to-run ZIP contains the CSV. For a GitHub clone, obtain the same source file through a permitted source and place it at `data/raw/india/india_analyst_jobs.csv` before rebuilding the pipeline. The committed processed CSVs can still be used by the dashboard/app without rebuilding.

Open `reports/dashboard.html` in a browser for the static dashboard. It supports pasted resume text; use Streamlit to upload PDF/DOCX/TXT files.

## Main outputs

| File | Purpose |
|---|---|
| `data/processed/jobs_clean.csv` | One row per retained posting |
| `data/processed/job_skills.csv` | One row per posting-skill pair |
| `data/processed/job_match_scores.csv` | Resume match and skill gaps for the selected resume |
| `data/processed/skill_demand_summary.csv` | Posting counts, shares and 95% Wilson intervals |
| `data/processed/skill_roi.csv` | Missing-skill “jobs crossing threshold” analysis |
| `data/processed/hiring_radar.sqlite` | Relational database for SQL analysis |
| `reports/insight_report.md` | Generated analysis report |
| `reports/dashboard.html` | Static interactive dashboard |

## How matching works

- A skill is counted when the configured taxonomy finds one of its explicit terms in the posting or resume text.
- `match_percent = matched detected skills / all detected skills in that posting × 100`.
- Postings with fewer than 3 detected skills are flagged `low_signal` and excluded from best-match and skill-priority views.
- `jobs_crossing` counts postings that move from below the selected threshold to at/above it after adding that one missing skill, holding all other skills constant.

This is **keyword coverage**, not semantic resume evaluation. It does not assess years of experience, proficiency, recency, education, location fit, visa eligibility, salary fit, or whether a skill is mandatory versus preferred. “Skill ROI” is a prioritisation proxy, not financial ROI or a guarantee of interviews.

## Validation and limitations

- Automated tests cover taxonomy boundaries, cleaning, deduplication, column mapping, resume parsing, match scoring and skill prioritisation.
- The committed outputs were regenerated from the bundled raw CSV during validation and matched the existing CSV outputs exactly before the salary edge-case fix.
- Skill-extraction precision and recall have **not** been measured against a human-labelled sample. Use `scripts/make_label_sheet.py`, label the rows, then run `scripts/evaluate_extraction.py`.
- The source dataset's licence and completeness have not been independently verified.
- The dataset is a 2025-06-10 scrape snapshot; it is not current vacancy data.
- Some postings have no detected skills. They remain in market denominators but cannot receive a meaningful match score.
- Seniority is inferred from titles and experience text; ambiguous titles may be misclassified.
- Salary analysis uses disclosed salary ranges only. Invalid/zero-floor ranges are excluded; salary coverage is too limited to be a market-wide benchmark.
- Scanned/image-only PDF resumes are not OCR-processed.

## Repository layout

```text
run_pipeline.py                 Rebuild all outputs
src/hiring_radar/                Ingestion, cleaning, extraction, scoring, SQL, reports
app/streamlit_app.py             Resume upload and analysis app
config/skill_taxonomy.csv        Editable skill dictionary
data/raw/india/                  Included India job snapshot
data/processed/                  Generated CSVs and SQLite database
sql/                             Database schema and named analysis queries
scripts/                         Human-label evaluation helpers
tests/                           Automated regression tests
docs/                            Methodology, interview guide and future scope
powerbi/                         Power BI import and modelling guide
reports/                          Generated dashboard and insight report
```
