script = [{"call": {"name": "list_students", "args": {}}},
          {"call": {"name": "get_attendance", "args": {"student_id": "KAL102"}}},
          {"call": {"name": "get_fees_due", "args": {"student_id": "KAL102"}}},
          {"text": "KAL102: 68% attendance and Rs 12,500 due."}]
simulate(script)
ns = load(code)
ns["LOG"].clear()
reset_trace()
simulate(script)
out = quiet(ns["run_agent"], "Who is at risk?")[0]
reqs = TRACE["requests"]
C.ok("The loop keeps going until the model answers in text", out and "KAL102" in out and len(reqs) == 4,
     f"{len(reqs)} model call(s); returned {out!r}.")
if len(reqs) == 4:
    last = json.dumps(reqs[3]["body"]["contents"])
    C.ok("Every step's request and result is resent (the model sees all of it)",
         last.count("functionCall") == 3 and last.count("functionResponse") == 3,
         "Append the model's turn and the function responses to messages on every step.")
    C.ok("Tool results are real data from your code", "12500" in last and "68" in last, "Send run_tool's result back.")
log = ns["LOG"]
C.ok("Each step is logged with the tool, args and result", len(log) == 3 and all({"tool", "args", "result"} <= set(e) for e in log),
     f"LOG: {log!r}")
reset_trace()
simulate([{"call": {"name": "list_students", "args": {}}}] * 20)
out = quiet(ns["run_agent"], "Loop forever", max_steps=4)[0]
C.ok("A model that never finishes is stopped at the step limit", len(TRACE["requests"]) == 4,
     f"{len(TRACE['requests'])} calls with max_steps=4. Replace while True with a bounded loop.")
C.ok("…and you get a clear message, not None", isinstance(out, str) and "limit" in out.lower(), f"Returned {out!r}.")
reset_trace()
simulate([{"call": {"name": "get_attendance", "args": {"student_id": "NOPE"}}}, {"text": "That id doesn't exist."}])
out = quiet(ns["run_agent"], "Check NOPE")[0]
fr = json.dumps(TRACE["requests"][-1]["body"]["contents"])
C.ok("A failing tool sends the error back to the model instead of crashing", "error" in fr and out,
     "run_tool already returns errors as data; make sure your loop sends them back.")
