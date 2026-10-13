import os
for f in ("facts.json", "reminder_state.json"):
    if os.path.exists(f):
        os.remove(f)
ns = load(code)
for f in ("facts.json", "reminder_state.json"):
    if os.path.exists(f):
        os.remove(f)
quiet(ns["remember"], "Wants a backend role")
quiet(ns["remember"], "Prefers Tamil")
quiet(ns["remember"], "Wants a backend role")
C.ok("remember() saves facts to facts.json", os.path.exists("facts.json"), "Write the list with json.dump.")
ns2 = load(code)  # a fresh start, as after closing the app
facts = quiet(ns2["load_facts"])[0]
C.ok("Facts survive a restart, without duplicates", facts == ["Wants a backend role", "Prefers Tamil"],
     f"load_facts() after a restart returned {facts!r}.")
C.ok("Facts reach the system instruction", "Prefers Tamil" in ns2["system_instruction"](facts), "")
os.path.exists("reminder_state.json") and os.remove("reminder_state.json")
sent = []


def flaky(s):
    if s == "KAL103" and not getattr(flaky, "fixed", False):
        raise ConnectionError("SMS gateway down")
    sent.append(s)


try:
    quiet(ns2["send_reminders"], ["KAL101", "KAL102", "KAL103", "KAL104"], flaky)
    crashed = False
except ConnectionError:
    crashed = True
C.ok("A failure part-way is allowed to stop the run", crashed and sent == ["KAL101", "KAL102"],
     f"Sent before the failure: {sent!r}.")
flaky.fixed = True
ns3 = load(code)  # restart after the crash
try:
    quiet(ns3["send_reminders"], ["KAL101", "KAL102", "KAL103", "KAL104"], flaky)
except Exception as e:  # noqa: BLE001
    C.ok("The second run completes", False, f"{type(e).__name__}: {e}")
C.ok("After a restart it resumes, and nobody gets a reminder twice",
     sent == ["KAL101", "KAL102", "KAL103", "KAL104"],
     f"Send order across both runs: {sent!r}. Save state after every send and skip students already done.")
