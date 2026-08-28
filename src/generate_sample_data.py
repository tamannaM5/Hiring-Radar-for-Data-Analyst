from pathlib import Path
import csv
import random


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUTPUT = RAW / "sample_job_postings.csv"


ROLE_TEMPLATES = [
    {
        "title": "Junior Data Analyst",
        "skills": ["SQL", "Excel", "Power BI", "Dashboarding", "Data Cleaning", "Statistics", "Stakeholder Communication"],
        "optional": ["Python", "pandas", "Business Storytelling", "Data Quality", "KPI Reporting"],
        "salary": (450000, 850000),
    },
    {
        "title": "Business Analyst",
        "skills": ["SQL", "Excel", "Requirements Gathering", "Stakeholder Communication", "KPI Reporting", "Power BI"],
        "optional": ["Jira", "Agile", "Business Storytelling", "Data Visualization", "Google Sheets"],
        "salary": (550000, 1000000),
    },
    {
        "title": "BI Analyst",
        "skills": ["SQL", "Power BI", "DAX", "Data Modeling", "Dashboarding", "ETL"],
        "optional": ["Power Query", "Snowflake", "Business Storytelling", "Data Quality", "Excel"],
        "salary": (650000, 1200000),
    },
    {
        "title": "Product Analyst",
        "skills": ["SQL", "Python", "A/B Testing", "Funnel Analysis", "Cohort Analysis", "Product Sense"],
        "optional": ["Statistics", "pandas", "Regression", "Dashboarding", "Business Storytelling"],
        "salary": (800000, 1500000),
    },
    {
        "title": "Marketing Data Analyst",
        "skills": ["SQL", "Excel", "Tableau", "Attribution Analysis", "Customer Segmentation", "Statistics"],
        "optional": ["Python", "Dashboarding", "KPI Reporting", "Business Storytelling", "Looker Studio"],
        "salary": (550000, 1050000),
    },
    {
        "title": "Operations Analyst",
        "skills": ["SQL", "Excel", "Dashboarding", "Forecasting", "Data Quality", "Stakeholder Communication"],
        "optional": ["Python", "Power BI", "Process Analysis", "KPI Reporting", "Advanced Excel"],
        "salary": (500000, 950000),
    },
    {
        "title": "Analytics Associate",
        "skills": ["SQL", "Python", "pandas", "Statistics", "Power BI", "Business Storytelling"],
        "optional": ["Regression", "Machine Learning", "Git", "Data Cleaning", "LLMs"],
        "salary": (700000, 1300000),
    },
    {
        "title": "Data Analyst Intern",
        "skills": ["SQL", "Excel", "Python", "Data Visualization", "Statistics", "Data Cleaning"],
        "optional": ["Google Sheets", "Power BI", "pandas", "Git", "Dashboarding"],
        "salary": (250000, 450000),
    },
]

COMPANIES = [
    "Northstar Retail",
    "FinEdge Labs",
    "HealthFlow",
    "CloudKart",
    "GrowthNest",
    "WorkWell",
    "Metro Mobility",
    "QuickShip",
    "PayWise",
    "VisionMart",
    "EduSpark",
    "DataSpring",
    "BrightCart",
    "PolicyPulse",
    "UrbanFoods",
]

LOCATIONS = ["Bengaluru", "Hyderabad", "Pune", "Mumbai", "Delhi", "Chennai", "Gurugram", "Noida", "Remote"]
WORK_MODES = ["Hybrid", "Remote", "Onsite"]
SOURCES = ["Sample Careers Page", "Sample Job Board", "Sample Company Site"]


def sentence_for_skills(required, optional):
    all_skills = required + optional
    return (
        "This role works with "
        + ", ".join(all_skills[:-1])
        + f", and {all_skills[-1]}. "
        + "The analyst will clean data, answer business questions, build recurring reporting, "
        + "explain insights to stakeholders, and recommend actions based on evidence."
    )


def main():
    random.seed(42)
    rows = []
    job_id = 1

    for month_day in range(1, 81):
        template = random.choice(ROLE_TEMPLATES)
        optional_count = random.randint(2, min(5, len(template["optional"])))
        optional = random.sample(template["optional"], optional_count)
        salary_min, salary_max = template["salary"]
        salary_min = salary_min + random.randint(-50000, 75000)
        salary_max = salary_max + random.randint(-75000, 125000)
        location = random.choice(LOCATIONS)
        work_mode = "Remote" if location == "Remote" else random.choice(WORK_MODES)

        rows.append(
            {
                "job_id": job_id,
                "title": template["title"],
                "company": random.choice(COMPANIES),
                "location": location,
                "work_mode": work_mode,
                "posted_date": f"2026-06-{((month_day - 1) % 28) + 1:02d}",
                "salary_min": max(salary_min, 200000),
                "salary_max": max(salary_max, salary_min + 100000),
                "source": random.choice(SOURCES),
                "url": f"https://example.com/job/{job_id}",
                "description": sentence_for_skills(template["skills"], optional),
            }
        )
        job_id += 1

    RAW.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows)} sample postings at {OUTPUT}")


if __name__ == "__main__":
    main()
