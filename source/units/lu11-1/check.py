replies = []
for i in range(1, 7):
    replies.append({"text": f"Reply {i}."})
# The summary call comes when history first exceeds 6 messages (on question 4).
script = replies[:3] + [{"text": "SUMMARY: Priya, second-year CSE, likes backend."}] + replies[3:]
simulate(script)
ns = load(code)
reqs = TRACE["requests"]
chat = [r for r in reqs if "systemInstruction" in (r["body"] or {})]
summ = [r for r in reqs if "systemInstruction" not in (r["body"] or {})]
C.ok("A summary call is made once the history grows past MAX_MESSAGES", len(summ) >= 1,
     "Call the model to summarise when len(history) > MAX_MESSAGES.")
if summ:
    s = json.dumps(summ[0]["body"]["contents"])
    C.ok("The summary call contains the oldest turns", "Priya" in s and "backend" in s,
         "Send the old messages (history[:-KEEP_RECENT]) to be summarised.")
longest = max(len(r["body"]["contents"]) for r in chat) if chat else 99
C.ok("No chat call ever resends more than MAX_MESSAGES + 1 messages", longest <= 7,
     f"The longest chat call resent {longest} messages.")
later = [r for r in chat if "SUMMARY" in json.dumps(r["body"].get("systemInstruction", ""))]
C.ok("After summarising, the summary travels in the system instruction", bool(later),
     "Add 'Summary of the earlier conversation: …' to the system instruction.")
C.ok("Only the most recent messages are kept after summarising",
     len(ns["history"]) <= ns["MAX_MESSAGES"] + 1, f"history now holds {len(ns['history'])} messages.")
