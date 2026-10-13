from collections import Counter
ns = load(code, name="__check__")
tests = {k: v for k, v in ns.items() if k.startswith("test_") and callable(v)}
VALID = ("present", "absent", "leave")


def m_no_lower(rows):
    out = {}
    for n, r in enumerate(rows, start=2):
        s = r["status"].strip()
        if s not in VALID:
            raise ValueError(f"line {n}: unknown status {s!r}")
        out.setdefault(r["campus"].strip(), Counter())[s] += 1
    return out


def m_no_trim(rows):
    out = {}
    for n, r in enumerate(rows, start=2):
        s = r["status"].strip().lower()
        if s not in VALID:
            raise ValueError(f"line {n}: unknown status {s!r}")
        out.setdefault(r["campus"], Counter())[s] += 1
    return out


def m_accepts_anything(rows):
    out = {}
    for r in rows:
        out.setdefault(r["campus"].strip(), Counter())[r["status"].strip().lower()] += 1
    return out


def m_wrong_line(rows):
    out = {}
    for n, r in enumerate(rows, start=1):
        s = r["status"].strip().lower()
        if s not in VALID:
            raise ValueError(f"line {n}: unknown status {s!r}")
        out.setdefault(r["campus"].strip(), Counter())[s] += 1
    return out


def run_all(impl):
    real = ns["summarise"]
    ns["summarise"] = impl
    failed = []
    for name, t in tests.items():
        try:
            quiet(t)
        except Exception:  # noqa: BLE001
            failed.append(name)
    ns["summarise"] = real
    return failed


C.ok("You have at least four tests", len(tests) >= 4, f"Found {len(tests)}: {sorted(tests)}.")
f = run_all(ns["summarise"])
C.ok("All your tests pass on the correct code", not f, f"These fail on correct code: {f}. A test must describe the spec, not a bug.")
for label, mut in [("drops .lower() on the status", m_no_lower),
                   ("forgets to trim campus names", m_no_trim),
                   ("accepts any status instead of raising", m_accepts_anything),
                   ("reports the wrong line number", m_wrong_line)]:
    caught = run_all(mut)
    C.ok(f"Catches the bug where the agent {label}", bool(caught),
         "None of your tests fail when this bug is planted. Write a test for that rule.")
