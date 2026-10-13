simulate([{"text": "FACTS: budget Rs 40,000; Robotics kits Rs 60,000."},
          {"text": "SCORES: Coding 5, Hackathon 4, Open Source 4, Robotics 1 (over budget)."},
          {"text": "MEMO: Launch Coding and Hackathon; Robotics exceeds the budget."}])
try:
    ns = load(code)
    err = None
except Exception as e:  # noqa: BLE001
    ns, err = {"__printed__": ""}, e
reqs = TRACE["requests"]
C.ok("The crew runs three tasks, one model call each", len(reqs) == 3 and err is None,
     f"{len(reqs)} call(s)" + (f"; error {type(err).__name__}: {err}" if err else ""))
sysi = [json.dumps(r["body"].get("systemInstruction", "")) for r in reqs]
C.ok("Each call is shaped by its agent's role", len(sysi) == 3 and "researcher" in sysi[0] and "analyst" in sysi[1] and "writer" in sysi[2],
     "Give each Task its agent=...")
if len(reqs) == 3:
    C.ok("The analyst reads the researcher's facts (context)", "FACTS:" in json.dumps(reqs[1]["body"]["contents"]),
         "Set context=[facts] on the scores task.")
    C.ok("The writer reads the analyst's scores (context)", "SCORES:" in json.dumps(reqs[2]["body"]["contents"]),
         "Set context=[scores] on the memo task.")
C.ok("The final memo and token usage are printed", "MEMO:" in ns["__printed__"] and "total_tokens" in ns["__printed__"],
     "Print result.raw and result.token_usage.")
