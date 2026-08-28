import pandas as pd

# Read merged dataset
df = pd.read_csv("data/raw/all_jobs.csv")

# Roles we want to keep
keywords = [
    "data analyst",
    "business analyst",
    "bi analyst",
    "business intelligence",
    "product analyst",
    "marketing analyst",
    "operations analyst",
    "analytics consultant",
    "data scientist"
]

# Filter jobs based on title
filtered = df[
    df["title"].str.lower().str.contains("|".join(keywords), na=False)
]

# Remove duplicates
filtered = filtered.drop_duplicates()

# Save filtered dataset
filtered.to_csv("data/processed/analytics_jobs.csv", index=False)

print("=" * 50)
print("Analytics jobs saved successfully!")
print("Total Analytics Jobs:", len(filtered))
print("=" * 50)
