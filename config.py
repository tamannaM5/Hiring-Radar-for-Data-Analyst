from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
SQL_DIR = ROOT / "sql"

TAXONOMY_PATH = CONFIG / "skill_taxonomy.csv"
SAMPLE_RESUME = ROOT / "data" / "sample_resume.txt"

# Sources from the original scrape: (path, market hint)
LINKEDIN_SOURCES = [
    (RAW / "linkedin-jobs-usa.csv", "USA"),
    (RAW / "linkedin-jobs-canada.csv", "Canada"),
    (RAW / "linkedin-jobs-africa.csv", "Africa"),
]
INDIA_DROP_IN = RAW / "india"      # any CSV/XLSX dropped here is ingested
MANUAL_DIR = RAW / "manual"        # pasted job descriptions (.txt)

# Roles kept in the analytics dataset (matched on lower-cased title)
ROLE_KEYWORDS = {
    "Data Analyst": ["data analyst", "data analytics", "analytics analyst"],
    "Business Analyst": ["business analyst"],
    "BI / Reporting": ["bi analyst", "business intelligence", "bi developer", "reporting analyst"],
    "Product Analyst": ["product analyst"],
    "Marketing Analyst": ["marketing analyst"],
    "Operations Analyst": ["operations analyst"],
    "Analytics Engineer": ["analytics engineer"],
    "Data Scientist": ["data scientist"],
}

# India detection with word boundaries. A plain substring "india" also matches Indiana.
INDIA_PATTERN = (
    r"\bindia\b|\bbengaluru\b|\bbangalore\b|\bmumbai\b|\bnavi mumbai\b|\bdelhi\b|\bnew delhi\b|"
    r"\bgurgaon\b|\bgurugram\b|\bnoida\b|\bhyderabad\b|\bpune\b|\bchennai\b|\bkolkata\b|"
    r"\bahmedabad\b|\bjaipur\b|\bchandigarh\b|\bmohali\b|\bkochi\b|\bindore\b|\blucknow\b|"
    r"\bcoimbatore\b|\bthiruvananthapuram\b|\bbhubaneswar\b|\bnagpur\b|\bvadodara\b|\branchi\b"
)

MIN_DESCRIPTION_CHARS = 150
MIN_SKILLS_FOR_RANKING = 3   # postings with fewer detected skills give meaningless match %
