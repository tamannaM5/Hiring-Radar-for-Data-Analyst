# Methodology and decisions

## Data and cleaning

The included `data/raw/india/india_analyst_jobs.csv` contains 4,280 analyst-oriented rows and records a scrape date of 2025-06-10. The upstream licence and full source population have not been independently verified.

The current pipeline produces 4,280 raw rows, 4,174 after analyst-title filtering, 3,845 after requiring at least 150 characters across description + skills text, and 3,329 unique postings after de-duplication (516 duplicate rows removed).

De-duplication uses normalized company, title and description/skills text. `locations_all` retains up to five observed locations for each duplicate group. Generated `job_id` values are sequential identifiers for this processed snapshot, not the original source IDs.

## Skill extraction

- Taxonomy: `config/skill_taxonomy.csv`.
- Terms are matched with explicit synonyms and boundary-aware regular expressions.
- The same extraction function is used for job postings and resumes.
- Ambiguous terms are constrained to reduce false positives (for example, bare “R” and “Spark” are not matched indiscriminately).

The current build extracts at least one skill from 2,253 of 3,329 retained postings. The remaining 1,076 have no detected taxonomy skill. Precision and recall have **not** been measured against a human-labelled evaluation set; do not call the extractor validated until that evaluation is completed.

## Resume match and skill priority

`match_percent = matched detected skills / all detected skills in a posting × 100`.

Postings with fewer than three detected skills are flagged low-signal and excluded from best-match and skill-priority views. A skill's `jobs_crossing` value counts postings that move from below the selected match threshold to at/above it after adding that one missing skill, holding all other skills constant.

This is keyword coverage, not semantic relevance, hiring probability or financial return. The method does not weight mandatory and preferred skills differently and does not account for proficiency, years of experience, location, salary or education.

## Salary

Indian LPA/Lacs ranges are converted to annual INR. Zero-floor or otherwise invalid salary ranges are excluded. Salary figures are based only on postings that disclose pay and should not be treated as a market-wide benchmark.

## Validation

Run `python -m unittest discover -s tests -v` and `python src/validate_outputs.py`. Unit tests cover taxonomy boundaries, cleaning, deduplication, ingestion mapping, resume parsing and scoring. Human-labelled precision/recall evaluation remains outstanding; use `scripts/make_label_sheet.py` and `scripts/evaluate_extraction.py`.

## Known limitations

- The source is a dated scrape snapshot, not live vacancies.
- Upstream licensing/reuse terms are not verified.
- Relative posting-age labels cannot be converted into reliable exact posting dates.
- Some retained postings have no detected taxonomy skills.
- Seniority is inferred from title and experience text and may be wrong for ambiguous titles.
- Mentions may include preferred skills; the extractor does not distinguish required from nice-to-have.
- The project does not fetch, apply to, or verify live job openings.
