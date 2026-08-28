# Power BI Dashboard Build Guide

## Dashboard Name

**Hiring Radar: Job Market Intelligence Dashboard**

## Data Files To Import

In Power BI Desktop, choose **Get Data > Text/CSV** and import these files:

```text
data/processed/job_match_scores.csv
data/processed/skill_demand_summary.csv
data/processed/skill_roi.csv
data/processed/category_demand_summary.csv
data/processed/job_skills.csv
```

## Recommended Pages

Create 4 report pages:

1. Market Overview
2. Skill Demand
3. Resume Match
4. Skill ROI Simulator

## Page 1: Market Overview

### Goal

Show the overall job market picture.

### Visuals

- Card: Total Postings
- Card: Unique Companies
- Card: Average Resume Match
- Card: Best Match
- Bar chart: Postings by Role
- Donut chart: Work Mode Split
- Bar chart: Average Salary by Role
- Table: Top Job Postings

### Slicers

- Role/title
- Work mode
- Location

## Page 2: Skill Demand

### Goal

Show which skills employers demand most.

### Visuals

- Bar chart: Top Skills by Posting Count
- Bar chart: Skill Demand by Category
- Matrix: Role vs Skill
- Table: Skill, Category, Posting Count

### Slicers

- Skill category
- Role/title

## Page 3: Resume Match

### Goal

Show how well the resume matches different jobs.

### Visuals

- Card: Average Match %
- Card: Best Match %
- Bar chart: Match % by Job Title
- Table: Title, Company, Location, Match %, Matched Skills, Missing Skills
- Conditional formatting on Match %

### Match Score Colors

- 75% and above: green
- 50% to 74%: yellow
- below 50%: red

## Page 4: Skill ROI Simulator

### Goal

Show which missing skills unlock the most job opportunities.

### Visuals

- Bar chart: Missing Skill vs Jobs Unlocked
- Table: Skill, Category, Jobs Unlocked
- Card: Top Recommended Skill
- Text box: Learning Recommendation

### Slicers

- Skill category

## Data Model

Recommended relationships:

```text
job_match_scores[job_id] 1 -> many job_skills[job_id]
skill_demand_summary[skill] 1 -> many job_skills[skill]
skill_roi[skill] can remain standalone for the ROI page
category_demand_summary can remain standalone for category charts
```

If Power BI warns about ambiguous relationships, keep only:

```text
job_match_scores[job_id] -> job_skills[job_id]
```

Use the other CSV files directly for summary visuals.

## DAX Measures

Create these measures in Power BI.

```DAX
Total Postings = DISTINCTCOUNT(job_match_scores[job_id])
```

```DAX
Unique Companies = DISTINCTCOUNT(job_match_scores[company])
```

```DAX
Average Match % = AVERAGE(job_match_scores[match_percent])
```

```DAX
Best Match % = MAX(job_match_scores[match_percent])
```

```DAX
Average Salary Midpoint =
AVERAGEX(
    job_match_scores,
    DIVIDE(/* salary is currently stored as job_match_scores[salary] */, 2)
)
```

```DAX
Skills Detected = DISTINCTCOUNT(job_skills[skill])
```

```DAX
Top Jobs Unlocked = MAX(skill_roi[jobs_unlocked])
```

```DAX
Posting Count = DISTINCTCOUNT(job_skills[job_id])
```

## Calculated Columns

Create this calculated column in `job_match_scores`:

```DAX
Salary Midpoint = DIVIDE(/* salary is currently stored as job_match_scores[salary] */, 2)
```

Create this calculated column:

```DAX
Match Band =
SWITCH(
    TRUE(),
    job_match_scores[match_percent] >= 75, "Strong Match",
    job_match_scores[match_percent] >= 50, "Medium Match",
    "Needs Improvement"
)
```

## Suggested Theme

Use a clean analyst-style theme:

- Background: `#F5F7FB`
- Main text: `#17202A`
- Accent green: `#0F766E`
- Accent blue: `#2563EB`
- Warning orange: `#B45309`

Avoid too much decoration. Recruiters should read the insights quickly.

## Best Screenshot For Resume/GitHub

Take screenshots of:

1. Market Overview page
2. Skill ROI Simulator page
3. Resume Match table with conditional formatting

Add these screenshots to the README later.

## Interview Explanation

Say:

> I built the backend in Python and SQL, then connected the processed CSV outputs to Power BI. The Power BI dashboard helps business users explore job market demand, resume match percentage, and high-ROI skills to learn next.

