# Interview guide: Hiring Radar

## 30-second pitch
"I built a pipeline that reads job postings, extracts the skills employers ask for, compares them with any resume, and ranks which missing skill unlocks the most jobs. When I audited it I found my raw scrape had 8,490 rows but only 431 unique postings, so I built de-duplication and rebuilt every number."

## Numbers you can defend (bundled data)
- 8,490 scraped rows -> 431 unique postings (USA/Canada/Africa, Jul-Nov 2022).
- SQL appears in 65% of postings (95% CI 61-70%); Python in 34%.
- Zero India postings in the bundled data; the pipeline ingests India CSVs when you add them.

## Questions to expect
- **Why de-duplicate?** The scraper captured the same posting many times (median 34 copies for repeated ones); counting rows inflated everything ~18x.
- **How accurate is extraction?** Say the truth: unit-tested on known false positives; precision/recall measured on a hand-labelled sample of 50 (run the scripts and quote your result once you have it).
- **What are the limitations?** 2022 data, no India rows yet, keyword-based, mentions are not requirements.
- **What would you do next?** Add 300+ current India postings, measure precision/recall, weight required vs preferred skills, add embeddings for synonyms.
- **Why regex rather than an LLM?** Deterministic, testable, free, explainable; an LLM could be a second pass for ambiguous terms.

## Resume bullets (use only after adding India data and measuring accuracy)
- Built a Python/SQL pipeline (pandas, SQLite, Streamlit) that de-duplicated 8,490 scraped rows to 431 postings and ranks skills by match uplift for any uploaded resume.
- Validated skill extraction with 18 unit tests and a hand-labelled sample (precision X%, recall Y%).
