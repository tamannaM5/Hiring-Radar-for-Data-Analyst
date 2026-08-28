# DAX Measures — Hiring Radar Phase 1

These measures are aligned to the actual processed CSV column names.

## Measures

```DAX
Total Postings =
DISTINCTCOUNT(job_match_scores[job_id])
```

```DAX
Unique Companies =
DISTINCTCOUNT(job_match_scores[company])
```

```DAX
Unique Locations =
DISTINCTCOUNT(job_match_scores[location])
```

```DAX
Average Match % =
AVERAGE(job_match_scores[match_percent])
```

```DAX
Best Match % =
MAX(job_match_scores[match_percent])
```

```DAX
Skills Detected =
DISTINCTCOUNT(job_skills[skill])
```

```DAX
Posting Count =
DISTINCTCOUNT(job_skills[job_id])
```

```DAX
Top Jobs Unlocked =
MAX(skill_roi[jobs_unlocked])
```

```DAX
Average Jobs Unlocked =
AVERAGE(skill_roi[jobs_unlocked])
```

## Work-mode measures

The actual source column is `onsite_remote`.

```DAX
Remote Postings =
CALCULATE(
    DISTINCTCOUNT(job_match_scores[job_id]),
    job_match_scores[onsite_remote] = "remote"
)
```

```DAX
Hybrid Postings =
CALCULATE(
    DISTINCTCOUNT(job_match_scores[job_id]),
    job_match_scores[onsite_remote] = "hybrid"
)
```

```DAX
Onsite Postings =
CALCULATE(
    DISTINCTCOUNT(job_match_scores[job_id]),
    job_match_scores[onsite_remote] = "onsite"
)
```

## Match Band

```DAX
Match Band =
SWITCH(
    TRUE(),
    job_match_scores[match_percent] >= 75, "Strong Match",
    job_match_scores[match_percent] >= 50, "Medium Match",
    "Needs Improvement"
)
```

> Note: salary fields in the finalized `job_match_scores.csv` are stored as the original `salary` field. Do not use the old `salary_min` / `salary_max` formulas unless those columns are added in a future version.
