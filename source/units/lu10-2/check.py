script = [{"call": {"name": "get_attendance", "args": {"student_id": "KAL102"}}},
          {"call": {"name": "send_reminder", "args": {"student_id": "KAL102", "message": "Please attend."}}},
          {"text": "Done."}]
simulate(script)
ns = load(code)
asked = []
ns["approve"] = lambda tool, args: (asked.append(tool), False)[1]
ns["SENT"].clear()
reset_trace()
simulate(script)
quiet(ns["run_agent"], "Remind KAL102")
C.ok("When the human says no, nothing is sent", ns["SENT"] == [], f"SENT: {ns['SENT']!r}.")
C.ok("The human is asked only for the risky tool, not for reading data", asked == ["send_reminder"],
     f"approve() was called for: {asked}.")
fr = json.dumps(TRACE["requests"][-1]["body"]["contents"]) if TRACE["requests"] else ""
C.ok("The model is told the action was declined", "declined" in fr,
     "Return {\"error\": \"a human declined this action\"} so the model can tell the user.")
ns["approve"] = lambda tool, args: True
reset_trace()
simulate(script)
quiet(ns["run_agent"], "Remind KAL102")
C.ok("When the human says yes, the reminder is sent once", ns["SENT"] == [("KAL102", "Please attend.")],
     f"SENT: {ns['SENT']!r}.")
