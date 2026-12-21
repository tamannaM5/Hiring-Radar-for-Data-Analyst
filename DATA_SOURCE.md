# Hiring Radar — Data Source

## Bundled file

- File: `data/raw/india/india_analyst_jobs.csv`
- Rows: 4,280
- Source field: `naukri.com`
- `scraped_at`: `2025-06-10` for all 4,280 rows
- Unique source `job_id` values: 4,280
- Scope: analyst-oriented subset from a larger India technology-jobs dataset, as described in the supplied project metadata.

The ZIP does not include the larger upstream source file, so its full row count and exact selection process cannot be independently reconstructed from this repository. The source's licence and redistribution permission have not been independently verified.

## Pipeline result

| Stage | Rows |
|---|---:|
| Bundled CSV | 4,280 |
| After role/title filter | 4,174 |
| After minimum text length (150 characters) | 3,845 |
| After de-duplication | 3,329 |
| Duplicate rows removed after text filter | 516 |

All retained postings are classified as India by the current pipeline.

## Important limitations

1. `posted_date_raw` mostly contains relative labels such as `Today`, `1 week ago`, and `3+ weeks ago`; exact posting dates cannot be reliably reconstructed.
2. The dataset is a 2025-06-10 snapshot, not a current list of vacancies.
3. Upstream licence/reuse terms need verification before public redistribution of the raw CSV.
4. Skill extraction precision and recall have not yet been measured against human labels.
5. Salary analysis uses disclosed pay only; invalid ranges are excluded.
