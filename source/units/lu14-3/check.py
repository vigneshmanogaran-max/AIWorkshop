good = [s for s in HOST_SESSIONS if any(not c["isError"] for c in s["calls"]) and s["answer"]]
bad = [s for s in HOST_SESSIONS if any(c["isError"] for c in s["calls"]) and s["answer"]]
C.ok("You asked the host a question it answered with a successful tool call", bool(good),
     "In the Ask tab, try: How many mentor vacancies are open at LPU, and who joins SRM AP this week?")
C.ok("You asked about a campus the server doesn't know, and the error reached the model",
     bool(bad), "In the Ask tab, try: How many vacancies are open at Vellore?")
if bad:
    ans = bad[-1]["answer"].lower()
    C.ok("…and the model admitted it, instead of inventing a number",
         not any(ch.isdigit() for ch in ans.replace("4-line", "")) or "valid" in ans or "not" in ans,
         f"The answer was: {bad[-1]['answer'][:160]!r}")
