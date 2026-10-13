simulate([{"text": "warm-up"}])
ns = load(code)
f = ns["ask_safely"]


def call(script):
    reset_trace()
    sleeps.waits.clear()
    simulate(script)
    try:
        return quiet(f, "Why learn SQL?")[0], None
    except Exception as e:  # noqa: BLE001
        return None, e


r, e = call([{"status": 503}, {"status": 429}, {"text": "SQL runs the world."}])
C.ok("After a 503 and a 429, it retries and returns the answer",
     r == "SQL runs the world.",
     f"It raised {type(e).__name__}." if e else f"It returned {r!r}.")
C.ok("…using exactly 3 attempts", TRACE["attempts"] == 3, f"It made {TRACE['attempts']}.")
w = list(sleeps.waits)
C.ok("…and waits before each retry, longer the second time",
     len(w) == 2 and w[0] >= 1 and w[1] > w[0],
     f"Waits recorded: {[round(x, 1) for x in w]}. Use time.sleep(2 ** attempt + random.random()).")

r, e = call([{"status": 403}, {"text": "should not get here"}])
C.ok("A 403 (wrong key) is not retried: 1 attempt, no waiting",
     TRACE["attempts"] == 1 and not sleeps.waits,
     f"It made {TRACE['attempts']} attempt(s) and waited {len(sleeps.waits)} time(s).")
C.ok("…and returns a friendly message that mentions 403",
     isinstance(r, str) and "403" in r,
     f"It raised {type(e).__name__}." if e else f"It returned {r!r}.")

r, e = call([{"network": True}])
C.ok("A dead network gives a friendly message, not a traceback",
     isinstance(r, str) and e is None,
     f"It raised {type(e).__name__}: {e}" if e else f"It returned {r!r}.")

r, e = call([{"status": 503}] * 4)
C.ok("When the service stays down, it stops after 4 attempts and 3 waits",
     TRACE["attempts"] == 4 and len(sleeps.waits) == 3 and isinstance(r, str),
     f"Attempts: {TRACE['attempts']}, waits: {len(sleeps.waits)}, returned {r!r}.")
