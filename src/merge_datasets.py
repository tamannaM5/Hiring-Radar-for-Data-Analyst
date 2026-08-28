import pandas as pd

print("Reading datasets...")

usa = pd.read_csv("data/raw/linkedin-jobs-usa.csv")
canada = pd.read_csv("data/raw/linkedin-jobs-canada.csv")
africa = pd.read_csv("data/raw/linkedin-jobs-africa.csv")

print("Merging...")

all_jobs = pd.concat([usa, canada, africa], ignore_index=True)

all_jobs = all_jobs.drop_duplicates()

all_jobs.to_csv("data/raw/all_jobs.csv", index=False)

print("Done!")
print("Total Jobs:", len(all_jobs))