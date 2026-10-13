ns = load(code)
ev = ns["evaluate"]
T = [("q1", "10th"), ("q2", "Rs 500"), ("q3", "don't know")]
def run(fn):
    try:
        return quiet(ev, fn, T)[0]
    except Exception as e:  # noqa: BLE001
        return f"error: {type(e).__name__}: {e}"
C.ok("A bot that gets everything right scores 3/3",
     run(lambda q: {"q1": "Due by the 10th.", "q2": "A fine of Rs 500.", "q3": "I don't know."}[q]) == (3, []),
     f"Got {run(lambda q: {'q1': 'Due by the 10th.', 'q2': 'A fine of Rs 500.', 'q3': 'I dont know.'}[q])!r}.")
C.ok("Case doesn't matter", run(lambda q: "DUE BY THE 10TH, A FINE OF RS 500, I DON'T KNOW") == (3, []),
     "Compare with .lower() on both sides.")
r = run(lambda q: "Due by the 10th.")
C.ok("It keeps going after a failure and lists the failed questions in order", r == (1, ["q2", "q3"]), f"Got {r!r}.")
def boom(q):
    if q == "q2":
        raise RuntimeError("API down")
    return "10th. I don't know."
r = run(boom)
C.ok("An exception from ask() counts as a failure, not a crash", r == (2, ["q2"]), f"Got {r!r}.")
r = run(lambda q: None)
C.ok("An empty (None) answer fails cleanly", r == (0, ["q1", "q2", "q3"]), f"Got {r!r}.")
