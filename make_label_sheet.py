"""Sample 50 postings and write a sheet you label by hand, to MEASURE extraction accuracy.

Fill the `true_skills` column with the skills the posting really asks for, separated by |.
Then run scripts/evaluate_extraction.py.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import pandas as pd  # noqa: E402

from hiring_radar import config  # noqa: E402
from hiring_radar.skills import extract_skills  # noqa: E402

jobs = pd.read_csv(config.PROCESSED / "jobs_clean.csv")
sample = jobs.sample(min(50, len(jobs)), random_state=42)
rows = []
for _, r in sample.iterrows():
    text = f"{r['title']} {r['description']} {r.get('skills_text', '')}"
    rows.append({"job_id": r["job_id"], "title": r["title"], "company": r["company"],
                 "predicted_skills": "|".join(sorted(extract_skills(text))),
                 "true_skills": "", "description_excerpt": str(r["description"])[:1500]})
out = ROOT / "data" / "label_sheet.csv"
pd.DataFrame(rows).to_csv(out, index=False)
print(f"Wrote {out}. Edit the true_skills column (use | between skills) and save.")
