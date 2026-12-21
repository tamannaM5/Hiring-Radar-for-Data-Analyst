# Hiring Radar — Future Scope

## Showcase direction

The current build is an India-focused analyst job-market intelligence prototype. The next step is to evolve it from a static analysis into a continuously refreshed career-intelligence product.

### 1. Fresher Radar
Filter entry-level postings and show the skills, cities, work modes and salary disclosure patterns associated with fresher-friendly roles.

### 2. City × Skill intelligence
Compare skill demand across Bengaluru, Mumbai, Pune, Hyderabad, Delhi/NCR, Chennai and other cities present in the data.

### 3. Resume market-fit
Allow a candidate to upload a PDF/DOCX/TXT resume, extract skills, compare against selected Indian roles, and show strong-match coverage plus skill gaps.

### 4. Skill opportunity / match lift
For each missing skill, count how many postings would cross a configurable match threshold after adding that skill. This is an analytical scenario, not a guarantee of employment.

### 5. Required vs preferred skills
Use NLP rules to distinguish must-have, preferred and contextual skill mentions rather than treating every mention equally.

### 6. Semantic matching
Compare the current transparent keyword method with TF-IDF and embedding-based semantic similarity. Report the differences and validate the matching quality on labelled examples.

### 7. Salary intelligence
Expand Indian salary analysis by role, city and experience, but only report segments with enough disclosed observations.

### 8. Monthly Hiring Radar
Create scheduled snapshots and compare skill demand over time. This would turn the project from a one-time dataset analysis into a monitoring product.

### 9. Automated refresh
Use an allowed API/public feed or permitted source, run the pipeline on a schedule, test the extraction, update the database and publish the refreshed dashboard.

### 10. AI Career Analyst
Add a natural-language interface that answers questions from the project's own database, for example: “Which skills are common in entry-level Data Analyst jobs in Bengaluru, and which of my missing skills would increase my strong-match coverage?”

## Recommended implementation order

1. Validate skill extraction on ~50 labelled postings.
2. Replace the demo resume with the candidate's real resume for personalized analysis.
3. Add Fresher Radar and City × Skill pages.
4. Add required/preferred weighting.
5. Add monthly snapshots and automated refresh.
6. Add semantic matching and benchmark it against the existing method.
