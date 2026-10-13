simulate([{"text": "Teaching 1, facilities 3 (I think), food 1..."}])
ns = load(code)
C.ok("Counting makes no API call at all", TRACE["attempts"] == 0,
     f"Your program called the model {TRACE['attempts']} time(s). Count with Python.")
f = ns["report"]
rows = [{"category": c, "sentiment": s} for c, s in [
    ("food", "negative"), ("food", "positive"), ("teaching", "negative"),
    ("needs_review", "needs_review"), ("other", "neutral")]]
try:
    r = quiet(f, rows)[0]
except Exception as e:  # noqa: BLE001
    r = {}
    C.ok("report() runs on new data", False, f"{type(e).__name__}: {e}")
C.ok("total is right", r.get("total") == 5, f"Got {r.get('total')!r}; expected 5.")
C.ok("by_category counts are right",
     dict(r.get("by_category", {})) == {"food": 2, "teaching": 1, "needs_review": 1, "other": 1},
     f"Got {r.get('by_category')!r}.")
C.ok("negative_share is a fraction (2 of 5 = 0.4)", abs((r.get("negative_share") or -1) - 0.4) < 1e-9,
     f"Got {r.get('negative_share')!r}. Divide negatives by the total.")
C.ok("needs_review is counted so a person can check them", r.get("needs_review") == 1,
     f"Got {r.get('needs_review')!r}.")
try:
    e = quiet(f, [])[0]
    C.ok("An empty list doesn't crash (no division by zero)", e.get("total") == 0 and e.get("negative_share") == 0,
         f"Got {e!r}.")
except Exception as ex:  # noqa: BLE001
    C.ok("An empty list doesn't crash (no division by zero)", False, f"{type(ex).__name__}: {ex}")
C.ok("Same input, same answer, every time", quiet(f, rows)[0] == quiet(f, rows)[0], "report() must be deterministic.")
