DROP TABLE IF EXISTS job_skills;
DROP TABLE IF EXISTS resume_skills;
DROP TABLE IF EXISTS skills;
DROP TABLE IF EXISTS job_postings;

CREATE TABLE job_postings (
  job_id INTEGER PRIMARY KEY,
  title TEXT NOT NULL,
  company TEXT,
  location TEXT,
  market TEXT NOT NULL,            -- India / North America / Africa / Other
  level TEXT NOT NULL,             -- Entry / Mid / Senior / Unspecified
  role_family TEXT,
  work_mode TEXT,
  posted_date TEXT,
  salary_min REAL,
  salary_max REAL,
  n_duplicates INTEGER,
  source TEXT,
  url TEXT,
  description TEXT
);

CREATE TABLE skills (
  skill TEXT PRIMARY KEY,
  category TEXT NOT NULL
);

CREATE TABLE job_skills (
  job_id INTEGER NOT NULL REFERENCES job_postings(job_id),
  skill TEXT NOT NULL REFERENCES skills(skill),
  PRIMARY KEY (job_id, skill)
);

CREATE TABLE resume_skills (
  skill TEXT PRIMARY KEY REFERENCES skills(skill)
);

CREATE INDEX idx_js_skill ON job_skills(skill);
CREATE INDEX idx_jp_market_level ON job_postings(market, level);
