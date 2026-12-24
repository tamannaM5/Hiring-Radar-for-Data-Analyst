# QA report — Hiring Radar ZIP

Audit target: `hiring-radar-india-ready(1).zip` (local working copy)

## Verified

- ZIP integrity: passed (no corrupt archive member).
- Raw CSV: 4,280 rows; 4,280 unique non-null source job IDs.
- Pipeline rerun: completed successfully using the bundled India CSV and demo resume.
- Cleaning funnel: 4,280 → 4,174 role-filtered → 3,845 text-qualified → 3,329 unique postings.
- Skills: 4,815 unique job-skill pairs across 2,253 postings; 1,076 retained postings have no extracted skill.
- Regenerated CSV outputs matched the pre-existing committed CSV outputs before the salary parser correction.
- Unit tests: 18/18 passed after adding a salary edge-case regression test.
- Output validation: 12/12 checks passed.
- Salary correction: excluded the single `0-20 Lacs PA` record from salary calculations; valid disclosed salary rows now 394 and median midpoint ₹11,00,000 annualised (dataset-only descriptive statistic).
- Dashboard HTML generated successfully; SQLite database generated successfully.

## Fixes made

1. Replaced stale README claims (8,490 rows / 431 unique postings / no India data) with the actual bundled dataset and current pipeline counts.
2. Aligned methodology and data-source documentation with the actual 150-character text filter and 4,280-row India file.
3. Corrected salary parsing so zero-floor or reversed Indian LPA ranges are treated as unavailable rather than valid salary observations.
4. Added regression tests for zero-floor and valid LPA ranges.
5. Added `src/validate_outputs.py` to check source/processed row counts, IDs, job-skill relationships, resume score math, demand totals and cleaning-funnel consistency.
6. Updated Power BI guidance to avoid an incorrect skill-share denominator and to describe `jobs_crossing` as a modelled threshold-crossing count, not financial ROI.
7. Rebuilt all generated outputs and report after the salary correction.

## Not yet verified / remaining limitations

- Streamlit is listed in `requirements.txt` but was not installed in the audit runtime, so the live Streamlit server could not be smoke-tested here. Install dependencies and run `streamlit run app/streamlit_app.py` on your machine.
- PDF/DOCX/TXT resume parsing logic has unit coverage for DOCX and validation paths; actual PDF upload in a running Streamlit browser was not end-to-end tested.
- Skill extraction precision/recall has not been measured against human-labelled examples.
- Original dataset licence and redistribution rights have not been independently verified. `.gitignore` continues to exclude the raw India CSV from normal Git commits until permission is confirmed.
- This is a 2025-06-10 snapshot, not a live job feed or a representative census of all Indian vacancies.
