def score_jobs(job_skills, resume_skills):
    resume_skill_set = set(resume_skills.loc[resume_skills["found_in_resume"] == 1, "skill"])
    rows = []

    for job_id, group in job_skills.groupby("job_id"):
        required = set(group["skill"])
        matched = sorted(required.intersection(resume_skill_set))
        missing = sorted(required.difference(resume_skill_set))
        match_percent = round((len(matched) / len(required)) * 100, 1) if required else 0

        rows.append(
            {
                "job_id": job_id,
                "total_detected_skills": len(required),
                "matched_skill_count": len(matched),
                "missing_skill_count": len(missing),
                "match_percent": match_percent,
                "matched_skills": ", ".join(matched),
                "missing_skills": ", ".join(missing),
            }
        )

    return rows


def calculate_skill_roi(job_skills, resume_skills):
    resume_skill_set = set(resume_skills.loc[resume_skills["found_in_resume"] == 1, "skill"])
    demand = job_skills.groupby(["skill", "category"])["job_id"].nunique().reset_index(name="jobs_unlocked")
    demand = demand[~demand["skill"].isin(resume_skill_set)]
    return demand.sort_values(["jobs_unlocked", "skill"], ascending=[False, True])
