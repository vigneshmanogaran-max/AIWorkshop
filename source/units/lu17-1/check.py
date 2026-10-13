import os
if os.path.exists("calls.jsonl"):
    os.remove("calls.jsonl")
simulate([{"text": "75% per subject."}] * 3)
ns = load(code)
if os.path.exists("calls.jsonl"):
    os.remove("calls.jsonl")
ns["CACHE"].clear(); ns["USAGE"].clear()
f = ns["safe_ask"]


def ask(user, q):
    reset_trace()
    simulate([{"text": f"Answer to: {q.strip()}"}])
    try:
        r = quiet(f, user, q)[0]
    except Exception as e:  # noqa: BLE001
        r = f"crashed: {type(e).__name__}"
    return r, TRACE["attempts"]


r, n = ask("S1", "What is the attendance rule?")
C.ok("A normal question is answered with one model call", n == 1 and "attendance rule" in r, f"{n} call(s); returned {r!r}.")
r, n = ask("S1", "  what is the ATTENDANCE rule?")
C.ok("The same question again comes from the cache (no model call)", n == 0 and "attendance rule" in r.lower(),
     f"{n} call(s). Key the cache on the trimmed, lower-cased question.")
for q, label in [("Call me on 9876543210", "a phone number"), ("Mail asha@example.com my marks", "an email address"),
                 ("My id is 1234 5678 9012", "a 12-digit ID number")]:
    r, n = ask("S1", q)
    C.ok(f"A question containing {label} is refused before the model sees it", n == 0 and "crashed" not in r,
         f"{n} call(s); returned {r!r}.")
r, n = ask("S1", "Hi")
C.ok("Too-short input is refused", n == 0 and "crashed" not in r, f"{n} call(s).")
calls = 0
for i in range(4):
    _, n = ask("S2", f"Different question number {i}?")
    calls += n
C.ok("A user is capped at DAILY_CAP model calls a day", calls == ns["DAILY_CAP"],
     f"S2 made {calls} model calls for 4 new questions; DAILY_CAP is {ns['DAILY_CAP']}.")
_, n = ask("S3", "A brand-new question from someone else?")
C.ok("The cap is per user: another user still gets answers", n == 1, f"{n} call(s).")
rows = []
if os.path.exists("calls.jsonl"):
    with open("calls.jsonl", encoding="utf-8") as fh:
        try:
            rows = [json.loads(l) for l in fh if l.strip()]
        except ValueError:
            rows = None
C.ok("Every event is logged as one JSON line (answered, cache hits, refusals)", rows is not None and len(rows) >= 10,
     f"calls.jsonl has {0 if rows is None else len(rows)} valid lines for 11 requests.")
C.ok("The log never stores the personal data itself", rows is not None and not any("9876543210" in json.dumps(r) or "asha@" in json.dumps(r) for r in rows),
     "Log the kind of PII found, never the number or address.")
