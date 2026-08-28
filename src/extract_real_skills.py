import pandas as pd
import os
import re

print("Starting skill extraction...")

# Load real filtered jobs
jobs = pd.read_csv("data/processed/analytics_jobs.csv")
print("Jobs loaded:", len(jobs))

# Find skill taxonomy
taxonomy_paths = [
    "data/raw/skill_taxonomy.csv",
    "data/processed/skill_taxonomy.csv",
    "data/skill_taxonomy.csv"
]

taxonomy = None

for path in taxonomy_paths:
    if os.path.exists(path):
        taxonomy = pd.read_csv(path)
        print("Taxonomy loaded from:", path)
        break

if taxonomy is None:
    raise FileNotFoundError("skill_taxonomy.csv not found")

# Prepare taxonomy
taxonomy["skill"] = taxonomy["skill"].astype(str)
taxonomy["category"] = taxonomy["category"].astype(str)
taxonomy["synonyms"] = taxonomy["synonyms"].fillna("").astype(str)

results = []

# Extract skills
for job_id, row in jobs.reset_index(drop=True).iterrows():

    text = (
        str(row.get("title", "")) + " " +
        str(row.get("description", ""))
    ).lower()

    for _, skill_row in taxonomy.iterrows():

        skill = skill_row["skill"]
        category = skill_row["category"]

        terms = [skill.lower()]

        if skill_row["synonyms"]:
            terms.extend([
                x.strip().lower()
                for x in skill_row["synonyms"].split(",")
                if x.strip()
            ])

        for term in terms:

            pattern = r"\b" + re.escape(term) + r"\b"

            if re.search(pattern, text):
                results.append({
                    "job_id": job_id + 1,
                    "skill": skill,
                    "category": category
                })
                break

# Create output
job_skills = pd.DataFrame(results)

job_skills = job_skills.drop_duplicates(
    subset=["job_id", "skill"]
)

os.makedirs("data/processed", exist_ok=True)

# Save job-level skills
job_skills.to_csv(
    "data/processed/job_skills.csv",
    index=False
)

# Skill demand summary
skill_summary = (
    job_skills
    .groupby(["skill", "category"])
    .size()
    .reset_index(name="posting_count")
    .sort_values("posting_count", ascending=False)
)

skill_summary.to_csv(
    "data/processed/skill_demand_summary.csv",
    index=False
)

print("=" * 50)
print("SKILL EXTRACTION COMPLETED!")
print("Jobs analysed:", len(jobs))
print("Skill matches:", len(job_skills))
print("Unique skills:", job_skills["skill"].nunique())
print("=" * 50)

print("\nTop 10 skills:")
print(skill_summary.head(10).to_string(index=False))