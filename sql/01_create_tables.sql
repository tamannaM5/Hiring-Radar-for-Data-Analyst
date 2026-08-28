DROP TABLE IF EXISTS job_skills;
DROP TABLE IF EXISTS resume_skills;
DROP TABLE IF EXISTS skills;
DROP TABLE IF EXISTS job_postings;

CREATE TABLE job_postings (
  job_id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  company TEXT NOT NULL,
  location TEXT,
  work_mode TEXT,
  posted_date TEXT,
  salary_min INTEGER,
  salary_max INTEGER,
  source TEXT,
  url TEXT,
  description TEXT
);

CREATE TABLE skills (
  skill_id INTEGER PRIMARY KEY AUTOINCREMENT,
  skill TEXT NOT NULL UNIQUE,
  category TEXT NOT NULL,
  synonyms TEXT
);

CREATE TABLE job_skills (
  job_id INTEGER NOT NULL,
  skill TEXT NOT NULL,
  category TEXT NOT NULL,
  FOREIGN KEY (job_id) REFERENCES job_postings(job_id)
);

CREATE TABLE resume_skills (
  skill TEXT NOT NULL,
  category TEXT NOT NULL,
  found_in_resume INTEGER NOT NULL
);
