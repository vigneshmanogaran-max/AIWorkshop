"""CPython sweep of exercise checks. Usage: python3 test_checks.py [lu07 lu08 ...]"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "py"))
import _lab  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
want = sys.argv[1:]


def run(ex, which):
    code = open(f"{ROOT}/units/{ex}/{which}.py").read()
    chk = open(f"{ROOT}/units/{ex}/check.py").read()
    return _lab.run_check(code, chk)


if not want or "lu14" in want:  # LU14-3 checks host sessions: make two
    _lab.run_program(open(f"{ROOT}/units/lu14-3/solution.py").read())
    _lab.simulate([{"call": {"name": "open_vacancies", "args": {"campus": "lpu"}}}, {"text": "LPU has 5."},
                   {"call": {"name": "open_vacancies", "args": {"campus": "vellore"}}},
                   {"text": "Vellore is not a campus I have; valid codes are srm-ap, lpu, kare."}])
    _lab.host_ask("LPU?", "m")
    _lab.host_ask("Vellore?", "m")
    _lab.stop_simulation()
bad = 0
for ex in sorted(os.listdir(f"{ROOT}/units")):
    if want and not any(ex.startswith(w) for w in want):
        continue
    out = {}
    for which in ("starter", "solution"):
        res = run(ex, which)
        out[which] = [r for r in res if r["pass"] is False], len(res)
    sf, sn = out["solution"]
    tf, tn = out["starter"]
    live_only = all("live" in f["label"] for f in sf)
    ok = (not sf) and (tf or ex == "lu14-3")
    bad += not ok
    print(f"{'OK  ' if ok else 'FAIL'} {ex:8} starter {tn - len(tf)}/{tn} | solution {sn - len(sf)}/{sn}"
          + "".join(f"\n     ✕ {f['label']} :: {f['why'][:160]}" for f in sf)
          + ("" if tf or ex == "lu14-3" else "\n     starter passes everything; it should fail at least one check"))
print("all good" if not bad else f"{bad} problem(s)")
