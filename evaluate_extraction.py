"""Precision / recall of skill extraction against your hand labels (data/label_sheet.csv)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import pandas as pd  # noqa: E402

sheet = pd.read_csv(ROOT / "data" / "label_sheet.csv").fillna("")
sheet = sheet[sheet["true_skills"].str.strip() != ""]
if sheet.empty:
    sys.exit("Fill the true_skills column first (at least 20 rows).")
tp = fp = fn = 0
per_skill = {}
for _, r in sheet.iterrows():
    pred = {s for s in r["predicted_skills"].split("|") if s}
    true = {s.strip() for s in r["true_skills"].split("|") if s.strip()}
    for s in pred & true: tp += 1; per_skill.setdefault(s, [0, 0, 0])[0] += 1
    for s in pred - true: fp += 1; per_skill.setdefault(s, [0, 0, 0])[1] += 1
    for s in true - pred: fn += 1; per_skill.setdefault(s, [0, 0, 0])[2] += 1
p = tp / (tp + fp) if tp + fp else 0
r = tp / (tp + fn) if tp + fn else 0
print(f"Labelled postings: {len(sheet)}\nPrecision: {p:.1%}\nRecall: {r:.1%}\nF1: {2*p*r/(p+r) if p+r else 0:.1%}")
print("\nWorst skills by false positives (fix these in the taxonomy):")
for s, (a, b, c) in sorted(per_skill.items(), key=lambda kv: -kv[1][1])[:8]:
    print(f"  {s:28s} tp={a} fp={b} fn={c}")
