simulate([{"text": "facts"}, {"text": "scores"}, {"text": "crew memo"}, {"text": "facts, scores and memo"}])
try:
    ns = load(code)
    err = None
except Exception as e:  # noqa: BLE001
    ns, err = {"__printed__": "", "DECISION": ""}, e
reqs = TRACE["requests"]
C.ok("The single-agent version makes exactly one model call", len(reqs) == 4 and err is None,
     f"{len(reqs)} calls in total (crew 3 + single ?)" + (f"; {type(err).__name__}: {err}" if err else ""))
if len(reqs) == 4:
    m = json.dumps(reqs[3]["body"]["contents"]).lower()
    C.ok("Its one task asks for facts, scores and the memo, from the brief",
         "fact" in m and "score" in m and "memo" in m and "40,000" in m, "Put all three steps and the BRIEF in one description.")
out = ns["__printed__"]
lines = [l for l in out.splitlines() if l.strip().startswith(("crew", "single"))]
C.ok("A comparison of calls and tokens is printed", len(lines) == 2 and " 3 " in f" {lines[0]} " and " 1 " in f" {lines[1]} ",
     f"Printed: {lines or out[:120]!r}. Show successful_requests and total_tokens for each.")
d = (ns.get("DECISION") or "").strip()
C.ok("Your decision is justified in at least two sentences, with evidence",
     d.count(".") >= 2 and any(w in d.lower() for w in ("call", "token", "cost", "cheaper")),
     "Say crew or single agent, and why: refer to calls, tokens or cost, and to quality.")
