import re
import unicodedata


def normalize_text(text):
    text = unicodedata.normalize("NFKC", str(text)).replace("&", " and ")
    return re.sub(r"\s+", " ", text.lower()).strip()


def compile_skill_patterns(taxonomy):
    patterns = []
    for _, row in taxonomy.iterrows():
        terms = [row["skill"]]
        if str(row.get("synonyms", "")).strip():
            terms.extend(str(row["synonyms"]).split(","))

        cleaned_terms = sorted({term.strip().lower() for term in terms if term.strip()}, key=len, reverse=True)
        term_pattern = "|".join(re.escape(term) for term in cleaned_terms)
        patterns.append(
            {
                "skill": row["skill"],
                "category": row["category"],
                "pattern": re.compile(rf"(?<![a-z0-9])({term_pattern})(?![a-z0-9])", re.IGNORECASE),
            }
        )
    return patterns


def extract_skills_from_text(text, patterns):
    normalized = normalize_text(text)
    matches = []
    for item in patterns:
        if item["pattern"].search(normalized):
            matches.append({"skill": item["skill"], "category": item["category"]})
    return matches
