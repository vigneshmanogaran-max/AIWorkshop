"""LU2 · Exercise 1: write tests that catch an agent's mistakes.

A coding agent wrote summarise() from this spec:
  - count statuses present / absent / leave per campus
  - status is case-insensitive and ignores spaces (" Present")
  - campus names are trimmed
  - any other status raises ValueError naming the line (first data row is line 2)
  - no rows gives an empty summary

It works today. Your tests are what will catch it when an agent "tidies up"
the code tomorrow. The check will plant four different bugs in summarise();
your tests must fail for every one of them, and pass on the real code.
"""
from collections import Counter

VALID = ("present", "absent", "leave")


def summarise(rows):
    """Turn CSV rows into {campus: Counter of statuses}."""
    summary = {}
    for line_no, row in enumerate(rows, start=2):
        campus = row["campus"].strip()
        status = row["status"].strip().lower()
        if status not in VALID:
            raise ValueError(f"line {line_no}: unknown status {status!r}")
        summary.setdefault(campus, Counter())[status] += 1
    return summary


def row(campus, status):
    return {"campus": campus, "status": status}


# ---------------- your tests: every function named test_... ----------------
def test_counts_per_campus():
    result = summarise([row("Chennai", "present"), row("Chennai", "absent"),
                        row("Pune", "present")])
    assert result["Chennai"]["present"] == 1
    assert result["Chennai"]["absent"] == 1
    assert result["Pune"]["present"] == 1


def test_status_is_case_and_space_insensitive():
    result = summarise([row("Pune", " Present "), row("Pune", "LEAVE")])
    assert result["Pune"]["present"] == 1
    assert result["Pune"]["leave"] == 1


def test_campus_name_is_trimmed():
    result = summarise([row(" Chennai ", "present")])
    assert list(result) == ["Chennai"]


def test_unknown_status_is_rejected():
    try:
        summarise([row("Chennai", "on duty")])
    except ValueError as e:
        assert "line 2" in str(e)
    else:
        raise AssertionError("an unknown status was accepted")


def test_empty_input_gives_empty_summary():
    assert summarise([]) == {}


# ---------------- a tiny test runner (pytest does this on a laptop) ----------------
if __name__ == "__main__":
    tests = [f for name, f in list(globals().items()) if name.startswith("test_")]
    for t in tests:
        try:
            t()
            print(f"PASS  {t.__name__}")
        except Exception as e:  # noqa: BLE001
            print(f"FAIL  {t.__name__}: {type(e).__name__} {e}")
