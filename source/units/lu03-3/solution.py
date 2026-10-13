"""LU3 · Exercise 3: totals are a job for code, not the model."""
from collections import Counter

rows = [
    {"category": "teaching", "sentiment": "positive"},
    {"category": "facilities", "sentiment": "negative"},
    {"category": "food", "sentiment": "neutral"},
    {"category": "facilities", "sentiment": "negative"},
    {"category": "needs_review", "sentiment": "needs_review"},
    {"category": "placements", "sentiment": "positive"},
]


def report(rows):
    """Return {"total": int, "by_category": {category: count},
    "negative_share": float between 0 and 1, "needs_review": int}."""
    by_category = Counter(r["category"] for r in rows)
    negatives = sum(1 for r in rows if r["sentiment"] == "negative")
    return {
        "total": len(rows),
        "by_category": dict(by_category),
        "negative_share": negatives / len(rows) if rows else 0.0,
        "needs_review": by_category["needs_review"],
    }


r = report(rows)
print(f"Total: {r.get('total')}")
for cat, n in sorted(r.get("by_category", {}).items()):
    print(f"  {cat:<13}{n}")
print(f"Negative share: {r.get('negative_share', 0):.0%}")
if r.get("needs_review"):
    print(f"Check by hand: {r['needs_review']} item(s) the model did not label")
