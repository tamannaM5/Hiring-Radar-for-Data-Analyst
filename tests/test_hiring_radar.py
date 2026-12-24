"""Run with:  python -m unittest discover -s tests   (no extra packages needed)"""
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd

from hiring_radar import clean, ingest, insights, resume, scoring
from hiring_radar.skills import extract_skills, load_taxonomy


class TestSkillExtraction(unittest.TestCase):
    def test_true_positives(self):
        got = extract_skills("Strong SQL, Power BI and Tableau; Python (pandas). Advanced Excel with pivot tables.")
        for s in ["SQL", "Power BI", "Tableau", "Python", "pandas", "Excel" if False else "Advanced Excel"]:
            self.assertIn(s, got)

    def test_bare_communication_is_not_a_skill(self):
        self.assertNotIn("Communication Skills", extract_skills("Our communication team sends a newsletter."))
        self.assertIn("Communication Skills", extract_skills("Excellent written and verbal communication skills."))

    def test_sheets_is_not_google_sheets(self):
        self.assertEqual(extract_skills("Review balance sheets and data sheets each quarter."), set())

    def test_sql_variants_but_not_nosql(self):
        self.assertIn("SQL", extract_skills("Experience with MySQL and PostgreSQL"))
        self.assertNotIn("SQL", extract_skills("Familiar with NoSQL stores"))

    def test_regression_testing_is_not_regression_analysis(self):
        self.assertNotIn("Regression", extract_skills("Run regression testing on releases"))
        self.assertIn("Regression", extract_skills("Build a linear regression model"))

    def test_looker_vs_looker_studio(self):
        self.assertEqual(extract_skills("Reports in Looker Studio"), {"Looker Studio"})
        self.assertEqual(extract_skills("Models in Looker"), {"Looker"})

    def test_bare_r_and_spark_are_not_matched(self):
        self.assertEqual(extract_skills("R&D team will spark growth in Q4, r u ready"), set())
        self.assertIn("R", extract_skills("Proficiency in Python, R, SQL"))
        self.assertIn("Spark", extract_skills("Experience with Apache Spark"))

    def test_taxonomy_is_valid(self):
        tax = load_taxonomy()
        self.assertFalse(tax["skill"].duplicated().any())
        self.assertTrue((tax["synonyms"].str.len() > 0).all())


class TestCleaning(unittest.TestCase):
    def test_indiana_is_not_india(self):
        self.assertEqual(clean.detect_market("Indiana, United States", "USA"), "North America")
        self.assertEqual(clean.detect_market("Bengaluru, Karnataka, India", "USA"), "India")
        self.assertEqual(clean.detect_market("Gurugram", ""), "India")

    def test_salary_parsing(self):
        self.assertEqual(clean.parse_salary("$80,000.00 - $110,000.00"), (80000.0, 110000.0))
        lo, hi = clean.parse_salary("$30.00 - $33.00")  # hourly -> annualised
        self.assertAlmostEqual(lo, 62400)
        self.assertEqual(clean.parse_salary("competitive"), (None, None))
        self.assertEqual(clean.parse_salary("0-20 Lacs PA"), (None, None))
        self.assertEqual(clean.parse_salary("5-12 Lacs PA"), (500000.0, 1200000.0))

    def test_level_classification(self):
        self.assertEqual(clean.classify_level("Junior Data Analyst", ""), "Entry")
        self.assertEqual(clean.classify_level("Senior Data Analyst", "Entry level"), "Senior")
        self.assertEqual(clean.classify_level("Data Analyst", "Mid-Senior level"), "Mid")
        self.assertEqual(clean.classify_level("Data Analyst", "0-2 Yrs"), "Entry")
        self.assertEqual(clean.classify_level("Data Analyst", "Not Applicable"), "Unspecified")

    def test_dedup_collapses_same_job_posted_in_many_cities(self):
        long = "Analyse data with SQL and Excel. " * 20
        base = dict(company="Acme", title="Data Analyst", description=long, skills_text="", salary_raw="",
                    posted_date="2022-10-01", seniority_raw="", work_mode="", url="", source="t", market_hint="USA")
        df = pd.DataFrame([{**base, "location": "Austin"}, {**base, "location": "Denver"},
                           {**base, "company": "Other", "location": "Austin"}])
        out, funnel = clean.clean([df])
        self.assertEqual(len(out), 2)
        self.assertEqual(funnel["duplicates_removed"], 1)
        self.assertEqual(int(out.loc[out.company == "Acme", "n_duplicates"].iloc[0]), 2)


class TestIngest(unittest.TestCase):
    def test_naukri_style_columns_are_mapped(self):
        raw = pd.DataFrame({"Job Title": ["Data Analyst"], "Company Name": ["X"], "Job Description": ["d"],
                            "Key Skills": ["SQL|Python"], "Experience Required": ["0-2 Yrs"], "Location": ["Pune"]})
        df, mapping, unmapped = ingest.map_columns(raw)
        self.assertEqual(df.loc[0, "title"], "Data Analyst")
        self.assertEqual(df.loc[0, "skills_text"], "SQL|Python")
        self.assertEqual(df.loc[0, "seniority_raw"], "0-2 Yrs")
        self.assertEqual(unmapped, [])


class TestResumeAndScoring(unittest.TestCase):
    def test_empty_resume_fails_loudly(self):
        with self.assertRaises(resume.ResumeError):
            resume.read_resume(b"   ", "cv.txt")
        with self.assertRaises(resume.ResumeError):
            resume.read_resume(b"x" * 200, "cv.exe")
        with self.assertRaises(resume.ResumeError):
            resume.resume_skills("Lorem ipsum dolor sit amet " * 10)

    def test_docx_resume_is_read(self):
        from docx import Document
        d = Document()
        d.add_paragraph("Skills: SQL, Python, Tableau and Excel. Built dashboards and KPI reports for sales teams.")
        buf = io.BytesIO()
        d.save(buf)
        text = resume.read_resume(buf.getvalue(), "cv.docx")
        self.assertTrue({"SQL", "Python", "Tableau"} <= resume.resume_skills(text))

    def test_match_and_roi(self):
        jobs = pd.DataFrame({"job_id": [1, 2, 3], "title": ["a", "b", "c"]})
        rows = [(1, s) for s in ["SQL", "Excel", "Tableau", "Python"]]      # 2 of 4 matched -> 50%
        rows += [(2, s) for s in ["SQL", "Excel", "Tableau"]]               # 2 of 3 -> 66.7%
        rows += [(3, s) for s in ["Tableau", "Python"]]                     # low signal (<3 skills)
        js = pd.DataFrame(rows, columns=["job_id", "skill"]).assign(category="x")
        mine = {"SQL", "Excel"}
        scored = scoring.score_jobs(jobs, js, mine)
        self.assertEqual(scored.set_index("job_id").loc[1, "match_percent"], 50.0)
        self.assertTrue(scored.set_index("job_id").loc[3, "low_signal"])
        roi = scoring.skill_roi(scored, js, mine, threshold=70)
        tab = roi.set_index("skill")
        self.assertEqual(tab.loc["Tableau", "jobs_requiring"], 2)   # low-signal job 3 excluded
        self.assertEqual(tab.loc["Tableau", "jobs_crossing"], 2)    # job1 50->75, job2 66.7->100
        self.assertNotIn("SQL", tab.index)                          # already have it

    def test_different_resumes_give_different_results(self):
        jobs = pd.DataFrame({"job_id": [1], "title": ["a"]})
        js = pd.DataFrame([(1, s) for s in ["SQL", "Tableau", "Python"]], columns=["job_id", "skill"]).assign(category="x")
        a = scoring.score_jobs(jobs, js, {"SQL"}).loc[0, "match_percent"]
        b = scoring.score_jobs(jobs, js, {"SQL", "Tableau", "Python"}).loc[0, "match_percent"]
        self.assertLess(a, b)


class TestInsights(unittest.TestCase):
    def test_wilson_ci_bounds(self):
        lo, hi = insights.wilson_ci(50, 100)
        self.assertLess(lo, 50)
        self.assertGreater(hi, 50)
        self.assertEqual(insights.wilson_ci(0, 0), (0.0, 0.0))


if __name__ == "__main__":
    unittest.main()
