"""LU3 · Exercise 3: totals are a job for code, not the model.

The tempting design: send every label to the model and ask it to count.
It may miscount, and re-running gives different totals.
"""
from google import genai

MODEL = "gemini-3.8-flash"
client = genai.Client()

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
    # TODO: replace this model call with plain Python.
    #       collections.Counter does most of the work. Handle an empty list.
    reply = client.models.generate_content(
        model=MODEL, contents=f"Count these labels and give totals: {rows}")
    print(reply.text)
    return {}


r = report(rows)
print(f"Total: {r.get('total')}")
for cat, n in sorted(r.get("by_category", {}).items()):
    print(f"  {cat:<13}{n}")
print(f"Negative share: {r.get('negative_share', 0):.0%}")
if r.get("needs_review"):
    print(f"Check by hand: {r['needs_review']} item(s) the model did not label")
