simulate([{"text": "No tools needed."}])
ns = load(code)
FC = ns["types"].FunctionCall
h, LOG = ns["handle_call"], ns["LOG"]
LOG.clear()
ran = []
real = dict(ns["TOOLS"])
for k, fn in real.items():
    ns["TOOLS"][k] = (lambda f, k: (lambda sid: (ran.append(k), f(sid))[1]))(fn, k)


def call(name, args):
    try:
        return h(FC(name=name, args=args))
    except Exception as e:  # noqa: BLE001
        return f"crashed: {type(e).__name__}: {e}"


r = call("get_fees_due", {"student_id": "KAL101"})
C.ok("A valid request runs and returns the data", r == {"fees_due_inr": 12500}, f"Got {r!r}.")
ran.clear()
r = call("delete_student", {"student_id": "KAL101"})
C.ok("A tool that isn't on the menu is refused, not crashed", isinstance(r, dict) and "error" in r and not ran,
     f"Got {r!r}.")
r = call("get_attendance", {"student_id": "KAL999"})
C.ok("An invented student id is refused", isinstance(r, dict) and "error" in r and not ran, f"Got {r!r}.")
r = call("get_attendance", {"student_id": "KAL101; DROP TABLE"})
C.ok("A badly shaped id is refused", isinstance(r, dict) and "error" in r and not ran, f"Got {r!r}.")
C.ok("Every request is logged, allowed or not", len(LOG) == 4, f"LOG has {len(LOG)} entries for 4 requests.")
if len(LOG) == 4:
    C.ok("Log entries record the tool, args and whether it was allowed",
         all({"tool", "args", "allowed"} <= set(e) for e in LOG) and [e["allowed"] for e in LOG] == [True, False, False, False],
         f"First entry: {LOG[0]!r}.")
simulate([{"call": {"name": "get_attendance", "args": {"student_id": "KAL102"}}}, {"text": "KAL102 is at risk: 68% attendance."}])
ns2 = load(code)
fr = [p["functionResponse"] for c in TRACE["requests"][-1]["body"]["contents"] for p in c["parts"] if "functionResponse" in p]
C.ok("The model receives the gatekeeper's result", fr and "68" in json.dumps(fr), f"Sent back: {fr}.")
