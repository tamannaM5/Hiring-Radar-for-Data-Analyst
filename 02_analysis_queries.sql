-- name: skill_demand_by_market
-- Share of postings that mention each skill, per market.
SELECT p.market, s.skill,
       COUNT(DISTINCT s.job_id) AS postings,
       ROUND(100.0 * COUNT(DISTINCT s.job_id) / t.n, 1) AS share_pct
FROM job_skills s
JOIN job_postings p ON p.job_id = s.job_id
JOIN (SELECT market, COUNT(*) AS n FROM job_postings GROUP BY market) t ON t.market = p.market
GROUP BY p.market, s.skill
ORDER BY p.market, postings DESC;

-- name: entry_level_skill_demand
-- What entry-level (fresher) postings ask for.
SELECT s.skill,
       COUNT(*) AS postings,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM job_postings WHERE level = 'Entry'), 1) AS share_pct
FROM job_skills s
JOIN job_postings p ON p.job_id = s.job_id
WHERE p.level = 'Entry'
GROUP BY s.skill
ORDER BY postings DESC
LIMIT 20;

-- name: resume_gap_ranked
-- Skills the loaded resume lacks, ranked by how many postings require them.
SELECT s.skill, COUNT(DISTINCT s.job_id) AS jobs_requiring
FROM job_skills s
LEFT JOIN resume_skills r ON r.skill = s.skill
WHERE r.skill IS NULL
GROUP BY s.skill
ORDER BY jobs_requiring DESC;

-- name: best_matching_jobs
-- Top postings for the loaded resume (>= 3 detected skills so match % is meaningful).
SELECT p.title, p.company, p.location, p.market, p.level,
       COUNT(*) AS required_skills,
       SUM(CASE WHEN r.skill IS NOT NULL THEN 1 ELSE 0 END) AS matched_skills,
       ROUND(100.0 * SUM(CASE WHEN r.skill IS NOT NULL THEN 1 ELSE 0 END) / COUNT(*), 1) AS match_percent
FROM job_postings p
JOIN job_skills s ON s.job_id = p.job_id
LEFT JOIN resume_skills r ON r.skill = s.skill
GROUP BY p.job_id
HAVING COUNT(*) >= 3
ORDER BY match_percent DESC, matched_skills DESC
LIMIT 25;

-- name: skill_pairs
-- Skills that show up together (tool stacks worth learning as a bundle).
SELECT a.skill AS skill_a, b.skill AS skill_b, COUNT(*) AS jobs_together
FROM job_skills a
JOIN job_skills b ON a.job_id = b.job_id AND a.skill < b.skill
GROUP BY a.skill, b.skill
HAVING COUNT(*) >= 10
ORDER BY jobs_together DESC
LIMIT 20;

-- name: skills_by_role_family
SELECT p.role_family, s.skill, COUNT(*) AS postings
FROM job_postings p JOIN job_skills s ON s.job_id = p.job_id
GROUP BY p.role_family, s.skill
ORDER BY p.role_family, postings DESC;
