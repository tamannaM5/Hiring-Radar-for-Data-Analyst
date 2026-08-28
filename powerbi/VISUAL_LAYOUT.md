# Power BI Visual Layout

## Page 1: Market Overview

Top row cards:

```text
Total Postings | Unique Companies | Average Match % | Average Salary Midpoint
```

Middle row:

```text
Left: Bar chart - Postings by title
Right: Donut chart - work_mode
```

Bottom row:

```text
Left: Bar chart - Average Salary Midpoint by title
Right: Table - title, company, location, work_mode, match_percent
```

## Page 2: Skill Demand

Top row:

```text
Card: Skills Detected
Card: Top Skill
Card: Most Common Category
```

Main visuals:

```text
Bar chart: skill_demand_summary[skill] vs skill_demand_summary[posting_count]
Bar chart: category_demand_summary[category] vs category_demand_summary[posting_count]
Matrix: job_skills[category], job_skills[skill], Posting Count
```

## Page 3: Resume Match

Top row:

```text
Average Match % | Best Match % | Total Postings
```

Main visuals:

```text
Bar chart: title vs average match_percent
Stacked bar: Match Band by title
Table: title, company, match_percent, matched_skills, missing_skills
```

Use conditional formatting on `match_percent`.

## Page 4: Skill ROI Simulator

Top row:

```text
Top Jobs Unlocked | Skills Detected | Total Postings
```

Main visuals:

```text
Bar chart: skill_roi[skill] vs skill_roi[jobs_unlocked]
Table: skill, category, jobs_unlocked
Text box: Recommended 30-day learning plan
```

Recommended text box:

```text
Learn the highest ROI missing skills first:
1. Business Storytelling
2. KPI Reporting
3. Data Quality

These skills improve job-market fit because they appear frequently in target postings but are missing from the sample resume.
```
