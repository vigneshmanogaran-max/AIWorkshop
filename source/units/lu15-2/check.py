simulate([{"text": "Draft one: rules are rules."}, {"text": "Draft two: we'll check his records."}])
try:
    ns = load(code)
    err = None
except Exception as e:  # noqa: BLE001
    ns, err = {"__printed__": "", "SENT": None}, e
C.ok("The graph runs without errors", err is None, f"{type(err).__name__}: {err}" if err else "")
out = ns["__printed__"]
C.ok("The graph pauses for a human before sending", out.count("DRAFT FOR APPROVAL") == 2,
     "Call interrupt() in approve(), compile with a checkpointer, and print each draft you're asked about.")
C.ok("A \"no\" sends the human's notes back to the drafter",
     len(TRACE["requests"]) == 2 and "check his attendance records" in json.dumps(TRACE["requests"][1]["body"]["contents"]),
     "When the answer isn't yes, return {\"notes\": \"HUMAN: \" + answer} so draft() sees it.")
C.ok("Only the approved draft is sent, once", ns.get("SENT") == ["Draft two: we'll check his records."],
     f"SENT: {ns.get('SENT')!r}.")
