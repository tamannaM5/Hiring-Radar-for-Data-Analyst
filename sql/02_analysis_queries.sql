-- 1. Most demanded skills
SELECT
  skill,
  category,
  COUNT(DISTINCT job_id) AS posting_count
FROM job_skills
GROUP BY skill, category
ORDER BY posting_count DESC, skill;

-- 2. Skill demand by role title
SELECT
  jp.title,
  js.skill,
  COUNT(*) AS mentions
FROM job_postings jp
JOIN job_skills js ON jp.job_id = js.job_id
GROUP BY jp.title, js.skill
ORDER BY jp.title, mentions DESC;

-- 3. Resume skill gaps ranked by market demand
SELECT
  js.skill,
  js.category,
  COUNT(DISTINCT js.job_id) AS jobs_requiring_skill
FROM job_skills js
LEFT JOIN resume_skills rs ON js.skill = rs.skill
WHERE COALESCE(rs.found_in_resume, 0) = 0
GROUP BY js.skill, js.category
ORDER BY jobs_requiring_skill DESC, js.skill;

-- 4. Best matching jobs
SELECT
  jp.title,
  jp.company,
  jp.location,
  jp.work_mode,
  COUNT(js.skill) AS total_detected_skills,
  SUM(CASE WHEN rs.found_in_resume = 1 THEN 1 ELSE 0 END) AS matched_skills,
  ROUND(100.0 * SUM(CASE WHEN rs.found_in_resume = 1 THEN 1 ELSE 0 END) / COUNT(js.skill), 1) AS match_percent
FROM job_postings jp
JOIN job_skills js ON jp.job_id = js.job_id
LEFT JOIN resume_skills rs ON js.skill = rs.skill
GROUP BY jp.job_id
ORDER BY match_percent DESC, matched_skills DESC;

-- 5. Skill pairs that appear together
SELECT
  a.skill AS skill_a,
  b.skill AS skill_b,
  COUNT(*) AS jobs_together
FROM job_skills a
JOIN job_skills b
  ON a.job_id = b.job_id
 AND a.skill < b.skill
GROUP BY a.skill, b.skill
HAVING jobs_together >= 2
ORDER BY jobs_together DESC, skill_a, skill_b;
