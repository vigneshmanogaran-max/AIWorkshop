simulate([{"text": "Dear parent, Arun will be fine."}, {"text": "State the 75% rule and offer a records check."},
          {"text": "Dear parent, the 75% rule applies; we will check his records."}, {"text": "OK"}])
ns = load(code)
reqs = TRACE["requests"]
C.ok("The first draft goes to the checker", len(reqs) >= 2, f"{len(reqs)} model call(s).")
if len(reqs) >= 3:
    C.ok("When the check fails, the graph loops back and the new draft sees the notes",
         "75% rule and offer" in json.dumps(reqs[2]["body"]["contents"]),
         "Route 'redo' back to draft; draft() already includes state['notes'].")
else:
    C.ok("When the check fails, the graph loops back to draft", False,
         "Add a conditional edge from check using route: {\"redo\": \"draft\", \"done\": END}.")
C.ok("It stops once the reviewer says OK (2 drafts, 4 calls)", len(reqs) == 4 and "Drafts made: 2" in ns["__printed__"],
     f"{len(reqs)} calls; output starts {ns['__printed__'][:40]!r}.")
reset_trace()
simulate([{"text": "draft"}, {"text": "Fix it."}] * 5)
ns2 = load(code)
C.ok("A reviewer who is never satisfied can't loop forever: stops at MAX_TRIES drafts",
     len(TRACE["requests"]) == 6 and "Drafts made: 3" in ns2["__printed__"],
     f"{len(TRACE['requests'])} calls. route() must return 'done' when tries reaches MAX_TRIES.")
r = ns["route"]
C.ok("route() returns 'redo' for notes that aren't OK", r({"notes": "Fix tone", "tries": 1, "draft": ""}) == "redo", "")
C.ok("route() returns 'done' for 'OK'", r({"notes": "OK", "tries": 1, "draft": ""}) == "done", "")
